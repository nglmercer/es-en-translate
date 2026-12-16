#!/usr/bin/env python3
"""Evaluate one directional CTranslate2 model without paying for the reverse direction."""

import argparse
import json
import sys
from pathlib import Path

import ctranslate2
from datasets import load_dataset
from transformers import AutoTokenizer

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evaluate_opus_ct2 import evaluate_direction, uses_auto_eos  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--tokenizer", required=True)
    parser.add_argument("--direction", choices=["en-es", "es-en"], required=True)
    parser.add_argument("--test-file", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--samples-out", default=None)
    parser.add_argument("--max-samples", type=int, default=100)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--max-len", type=int, default=256)
    parser.add_argument("--beam-size", type=int, default=2)
    parser.add_argument("--inter-threads", type=int, default=1)
    parser.add_argument("--intra-threads", type=int, default=4)
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    args = parser.parse_args()

    ds = load_dataset("json", data_files=args.test_file, split="train")
    rows = list(ds.select(range(min(args.max_samples, len(ds)))))
    tokenizer = AutoTokenizer.from_pretrained(args.tokenizer)
    translator = ctranslate2.Translator(args.model, device=args.device, inter_threads=args.inter_threads, intra_threads=args.intra_threads)
    metrics, samples = evaluate_direction(
        translator,
        tokenizer,
        rows,
        args.direction,
        args.batch_size,
        args.beam_size,
        args.max_len,
        auto_eos=uses_auto_eos(args.model),
    )
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps({args.direction: metrics}, indent=2), encoding="utf-8")
    if args.samples_out:
        with open(args.samples_out, "w", encoding="utf-8") as f:
            for row in samples:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({args.direction: metrics}, indent=2))


if __name__ == "__main__":
    main()
