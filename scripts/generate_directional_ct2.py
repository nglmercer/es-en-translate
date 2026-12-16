#!/usr/bin/env python3
"""Generate directional sequence-level distillation data with a CTranslate2 teacher."""

import argparse
import json
import re
import time
from pathlib import Path

import ctranslate2
import sentencepiece as spm

WS_RE = re.compile(r"\s+")


def clean(text):
    return WS_RE.sub(" ", text.strip())


def batched(items, size):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def encode(sp, text, auto_eos):
    tokens = sp.encode(text, out_type=str)
    if not auto_eos:
        tokens.append("</s>")
    return tokens


def decode(sp, tokens):
    tokens = [x for x in tokens if x not in {"</s>", "<s>", "<pad>"}]
    return clean(sp.decode(tokens))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--direction", choices=["en-es", "es-en"], required=True)
    parser.add_argument("--teacher-name", default="ct2-teacher")
    parser.add_argument("--max-pairs", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=192)
    parser.add_argument("--max-len", type=int, default=192)
    parser.add_argument("--beams", type=int, default=2)
    parser.add_argument("--device", default="cuda")
    args = parser.parse_args()

    rows = []
    with open(args.input, encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
            if args.max_pairs and len(rows) >= args.max_pairs:
                break

    source_key = "en" if args.direction == "en-es" else "es"
    target_key = "es" if args.direction == "en-es" else "en"
    model_path = Path(args.model)
    config = json.loads((model_path / "config.json").read_text(encoding="utf-8"))
    auto_eos = bool(config.get("add_source_eos"))
    source_sp = spm.SentencePieceProcessor(model_file=str(model_path / "source.spm"))
    target_sp = spm.SentencePieceProcessor(model_file=str(model_path / "target.spm"))
    compute_type = "int8_float16" if args.device == "cuda" else "int8"
    translator = ctranslate2.Translator(str(model_path), device=args.device, compute_type=compute_type, inter_threads=1, intra_threads=1)

    indexed = sorted(enumerate(rows), key=lambda item: len(item[1][source_key]))
    outputs = [None] * len(rows)
    done = 0
    start = time.time()
    for batch in batched(indexed, args.batch_size):
        sources = [encode(source_sp, row[source_key], auto_eos) for _, row in batch]
        results = translator.translate_batch(sources, beam_size=args.beams, max_decoding_length=args.max_len, no_repeat_ngram_size=3)
        for (original_idx, _), result in zip(batch, results):
            outputs[original_idx] = decode(target_sp, result.hypotheses[0])
        done += len(batch)
        if done % (args.batch_size * 5) < args.batch_size:
            print(json.dumps({"done": done, "rows_per_second": round(done / max(time.time() - start, 1e-9), 2)}), flush=True)

    with open(args.output, "w", encoding="utf-8") as f:
        for row, target in zip(rows, outputs):
            out = dict(row)
            out[source_key] = row[source_key]
            out[target_key] = target
            out["direction"] = args.direction
            out["teacher"] = args.teacher_name
            f.write(json.dumps(out, ensure_ascii=False) + "\n")
    print(json.dumps({"output": args.output, "rows": len(rows), "seconds": round(time.time() - start, 2)}, indent=2))


if __name__ == "__main__":
    main()
