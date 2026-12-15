#!/usr/bin/env python3
import argparse
import json
import time
from pathlib import Path

import ctranslate2
import sacrebleu
from datasets import load_dataset
from transformers import PreTrainedTokenizerFast


def batched(items, size):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def encode_source(tokenizer, text, direction, max_len):
    tag = "<to_es>" if direction == "en-es" else "<to_en>"
    ids = tokenizer(f"{tag} {text}", add_special_tokens=False)["input_ids"][: max_len - 1]
    ids.append(tokenizer.eos_token_id)
    return tokenizer.convert_ids_to_tokens(ids)


def decode_tokens(tokenizer, tokens):
    ids = []
    for token in tokens:
        token_id = tokenizer.convert_tokens_to_ids(token)
        if token_id is not None and token_id >= 0:
            ids.append(token_id)
    return tokenizer.decode(ids, skip_special_tokens=True).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--tokenizer", default=None)
    parser.add_argument("--test-file", default="data/test.jsonl")
    parser.add_argument("--out", default=None)
    parser.add_argument("--max-samples", type=int, default=500)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--max-len", type=int, default=128)
    parser.add_argument("--beam-size", type=int, default=4)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--inter-threads", type=int, default=1)
    parser.add_argument("--intra-threads", type=int, default=4)
    args = parser.parse_args()

    tokenizer = PreTrainedTokenizerFast.from_pretrained(args.tokenizer or args.model)
    translator = ctranslate2.Translator(
        args.model,
        device=args.device,
        inter_threads=args.inter_threads,
        intra_threads=args.intra_threads,
    )
    ds = load_dataset("json", data_files=args.test_file, split="train")
    rows = list(ds.select(range(min(args.max_samples, len(ds)))))

    result = {}
    output_rows = []
    for direction in ["en-es", "es-en"]:
        source_key = "en" if direction == "en-es" else "es"
        target_key = "es" if direction == "en-es" else "en"
        refs = [row[target_key] for row in rows]
        hyps = []
        start = time.time()
        for batch_rows in batched(rows, args.batch_size):
            sources = [encode_source(tokenizer, row[source_key], direction, args.max_len) for row in batch_rows]
            results = translator.translate_batch(
                sources,
                target_prefix=[[tokenizer.pad_token]] * len(sources),
                beam_size=args.beam_size,
                max_decoding_length=args.max_len,
                no_repeat_ngram_size=3,
            )
            hyps.extend(decode_tokens(tokenizer, result.hypotheses[0]) for result in results)
        elapsed = time.time() - start
        bleu = sacrebleu.corpus_bleu(hyps, [refs])
        chrf = sacrebleu.corpus_chrf(hyps, [refs])
        result[direction] = {
            "bleu": round(bleu.score, 2),
            "chrf++": round(chrf.score, 2),
            "n": len(rows),
            "seconds": round(elapsed, 2),
            "sentences_per_second": round(len(rows) / max(elapsed, 1e-9), 2),
        }
        for row, hyp, ref in zip(rows, hyps, refs):
            output_rows.append({"direction": direction, "source": row[source_key], "hypothesis": hyp, "reference": ref})

    out = Path(args.out) if args.out else Path(args.model) / "evaluation_ct2.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    with (out.parent / "evaluation_ct2_samples.jsonl").open("w", encoding="utf-8") as f:
        for row in output_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print(f"written {out}")


if __name__ == "__main__":
    main()
