#!/usr/bin/env python3
"""Create a length-balanced parallel corpus with multi-sentence resampling.

The augmentation follows the same simple idea as Multi-Sentence Resampling and
mixSeq: concatenate several independent parallel pairs on both the source and
target side. It is intended to reduce the short-sentence bias of sentence-level
MT corpora, not to create coherent documents.
"""

import argparse
import json
import random
from pathlib import Path


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def joined(items):
    return {
        "en": " ".join(row["en"].strip() for row in items),
        "es": " ".join(row["es"].strip() for row in items),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--original-count", type=int, default=20000)
    parser.add_argument("--augmented-count", type=int, default=5000)
    parser.add_argument("--seed", type=int, default=43)
    parser.add_argument("--max-words", type=int, default=180)
    args = parser.parse_args()

    random.seed(args.seed)
    rows = read_jsonl(args.input)
    pool = [
        row for row in rows
        if 5 <= len(row["en"].split()) <= 80 and 5 <= len(row["es"].split()) <= 90
    ]
    original = random.sample(rows, min(args.original_count, len(rows)))

    augmented = []
    while len(augmented) < args.augmented_count:
        count = random.choice([3, 3, 4, 4, 5])
        row = joined(random.sample(pool, count))
        if len(row["en"].split()) <= args.max_words and len(row["es"].split()) <= args.max_words:
            augmented.append(row)

    output = original + augmented
    random.shuffle(output)
    write_jsonl(args.output, output)

    aug_mean = sum(len(row["en"].split()) for row in augmented) / max(len(augmented), 1)
    print(json.dumps({
        "output": str(Path(args.output)),
        "rows": len(output),
        "original": len(original),
        "augmented": len(augmented),
        "augmented_mean_en_words": round(aug_mean, 2),
    }, indent=2))


if __name__ == "__main__":
    main()
