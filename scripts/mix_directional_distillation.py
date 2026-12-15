#!/usr/bin/env python3
import argparse
import json
import random


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--distill-file", default="data/base_distill.jsonl")
    parser.add_argument("--real-file", default="data/train_shuffled.jsonl")
    parser.add_argument("--output-prefix", default="data/base_distill_mix")
    parser.add_argument("--per-direction", type=int, default=20000)
    parser.add_argument("--real-per-direction", type=int, default=20000)
    parser.add_argument("--real-offset", type=int, default=20000)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    distill = read_jsonl(args.distill_file)
    real = read_jsonl(args.real_file)
    rng = random.Random(args.seed)
    for direction in ("en-es", "es-en"):
        rows = [row for row in distill if row.get("direction") == direction][: args.per_direction]
        rows.extend(real[args.real_offset : args.real_offset + args.real_per_direction])
        rng.shuffle(rows)
        out = f"{args.output_prefix}-{direction}.jsonl"
        write_jsonl(out, rows)
        print(out, len(rows))


if __name__ == "__main__":
    main()
