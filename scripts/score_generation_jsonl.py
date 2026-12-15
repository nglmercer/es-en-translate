#!/usr/bin/env python3
import argparse
import json

import sacrebleu


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("jsonl")
    parser.add_argument("--out", default=None)
    args = parser.parse_args()
    rows = [json.loads(line) for line in open(args.jsonl, encoding="utf-8") if line.strip()]
    hyps = [row["hypothesis"] for row in rows]
    refs = [row["reference"] for row in rows]
    result = {
        "n": len(rows),
        "bleu": round(sacrebleu.corpus_bleu(hyps, [refs]).score, 2),
        "chrf++": round(sacrebleu.corpus_chrf(hyps, [refs], word_order=2).score, 2),
    }
    text = json.dumps(result, indent=2)
    print(text)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(text + "\n")


if __name__ == "__main__":
    main()
