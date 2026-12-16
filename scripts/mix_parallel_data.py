#!/usr/bin/env python3
"""Mix parallel EN-ES JSONL files with optional per-file row limits."""

import argparse
import json
import random


def read_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", action="append", required=True, help="path or path:count")
    parser.add_argument("--output", required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--strip-extra", action="store_true")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    output = []
    counts = {}
    for spec in args.input:
        if ":" in spec and spec.rsplit(":", 1)[1].isdigit():
            path, count_text = spec.rsplit(":", 1)
            count = int(count_text)
        else:
            path, count = spec, None
        rows = read_jsonl(path)
        rng.shuffle(rows)
        if count is not None:
            rows = rows[:count]
        if args.strip_extra:
            rows = [{"en": row["en"], "es": row["es"]} for row in rows]
        counts[path] = len(rows)
        output.extend(rows)
    rng.shuffle(output)
    with open(args.output, "w", encoding="utf-8") as f:
        for row in output:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({"output": args.output, "rows": len(output), "inputs": counts}, indent=2))


if __name__ == "__main__":
    main()
