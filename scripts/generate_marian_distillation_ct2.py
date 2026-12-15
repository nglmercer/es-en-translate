#!/usr/bin/env python3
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


def load_rows(path, max_pairs):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
            if max_pairs and len(rows) >= max_pairs:
                break
    return rows


def ct2_config(model_path):
    path = Path(model_path) / "config.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def encode(source_sp, text, target_prefix, auto_eos):
    tokens = source_sp.encode(text, out_type=str)
    if target_prefix:
        tokens.insert(0, target_prefix)
    if not auto_eos:
        tokens.append("</s>")
    return tokens


def decode(target_sp, tokens):
    tokens = [token for token in tokens if token not in {"</s>", "<s>", "<pad>"}]
    return clean(target_sp.decode(tokens))


def generate_direction(model_path, rows, direction, target_prefix, batch_size, max_len, beams):
    source_key = "en" if direction == "en-es" else "es"
    source_sp = spm.SentencePieceProcessor(model_file=str(Path(model_path) / "source.spm"))
    target_sp = spm.SentencePieceProcessor(model_file=str(Path(model_path) / "target.spm"))
    auto_eos = bool(ct2_config(model_path).get("add_source_eos"))
    translator = ctranslate2.Translator(model_path, device="cuda", compute_type="int8_float16", inter_threads=1, intra_threads=1)
    indexed = sorted(enumerate(rows), key=lambda item: len(item[1][source_key]))
    outputs = [None] * len(rows)
    start = time.time()
    done = 0
    for batch in batched(indexed, batch_size):
        sources = [encode(source_sp, row[source_key], target_prefix, auto_eos) for _, row in batch]
        results = translator.translate_batch(
            sources,
            beam_size=beams,
            max_decoding_length=max_len,
            no_repeat_ngram_size=3,
        )
        for (original_idx, _), result in zip(batch, results):
            outputs[original_idx] = decode(target_sp, result.hypotheses[0])
        done += len(batch)
        if done % (batch_size * 10) < batch_size:
            print(json.dumps({"direction": direction, "done": done, "rows_per_second": round(done / max(time.time() - start, 1e-9), 2)}), flush=True)
    elapsed = time.time() - start
    print(json.dumps({"direction": direction, "done": done, "seconds": round(elapsed, 2), "rows_per_second": round(done / max(elapsed, 1e-9), 2)}), flush=True)
    return outputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--en-es-model", default="artifacts/es-en-translate/base-en-es-int8")
    parser.add_argument("--es-en-model", default="artifacts/es-en-translate/base-es-en-int8")
    parser.add_argument("--input", default="data/train_shuffled.jsonl")
    parser.add_argument("--output", default="data/base_distill.jsonl")
    parser.add_argument("--max-pairs", type=int, default=20000)
    parser.add_argument("--batch-size", type=int, default=256)
    parser.add_argument("--max-len", type=int, default=64)
    parser.add_argument("--beams", type=int, default=2)
    args = parser.parse_args()

    rows = load_rows(args.input, args.max_pairs)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as out_file:
        for direction, model_path, target_prefix in [
            ("en-es", args.en_es_model, ">>spa<<"),
            ("es-en", args.es_en_model, None),
        ]:
            outputs = generate_direction(model_path, rows, direction, target_prefix, args.batch_size, args.max_len, args.beams)
            for row, target in zip(rows, outputs):
                if direction == "en-es":
                    out = {"en": row["en"], "es": target, "direction": direction, "teacher": "base"}
                else:
                    out = {"en": target, "es": row["es"], "direction": direction, "teacher": "base"}
                out_file.write(json.dumps(out, ensure_ascii=False) + "\n")
            out_file.flush()
    print(f"written {output_path}")


if __name__ == "__main__":
    main()
