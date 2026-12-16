#!/usr/bin/env python3
"""Mix general parallel data with monolingual social text distilled by a teacher."""

import argparse
import json
import random
from collections import defaultdict


def read_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return rows


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def convert_teacher(rows, direction, hypotheses_per_input):
    grouped = defaultdict(list)
    for row in rows:
        grouped[row["task_key"]].append(row)
    output = []
    for key in sorted(grouped):
        hyps = sorted(grouped[key], key=lambda x: x.get("hypothesis_rank", 0))
        seen = set()
        for hyp in hyps:
            target = hyp["target_text"]
            if target in seen:
                continue
            seen.add(target)
            if direction == "en-es":
                output.append({"en": hyp["source_text"], "es": target})
            else:
                output.append({"es": hyp["source_text"], "en": target})
            if len(seen) >= hypotheses_per_input:
                break
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--general-input", required=True)
    parser.add_argument("--teacher-input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--direction", choices=["en-es", "es-en"], required=True)
    parser.add_argument("--general-count", type=int, default=20000)
    parser.add_argument("--synthetic-count", type=int, default=4000)
    parser.add_argument("--hypotheses-per-input", type=int, default=1)
    parser.add_argument("--seed", type=int, default=46)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    general = read_jsonl(args.general_input)
    teacher = read_jsonl(args.teacher_input)
    general_rows = rng.sample(general, min(args.general_count, len(general)))
    synthetic = convert_teacher(teacher, args.direction, args.hypotheses_per_input)
    rng.shuffle(synthetic)
    synthetic_rows = synthetic[:args.synthetic_count]
    output = general_rows + synthetic_rows
    rng.shuffle(output)
    write_jsonl(args.output, output)
    print(json.dumps({
        "output": args.output,
        "rows": len(output),
        "general": len(general_rows),
        "synthetic": len(synthetic_rows),
        "teacher_hypotheses_available": len(synthetic),
    }, indent=2))


if __name__ == "__main__":
    main()
