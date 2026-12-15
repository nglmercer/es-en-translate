#!/usr/bin/env python3
import argparse
import json
import random
from pathlib import Path


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--real", default="data/train.jsonl")
    parser.add_argument("--teacher", default="data/teacher_directional.jsonl")
    parser.add_argument("--output", default="data/distill_train.jsonl")
    parser.add_argument("--real-pairs", type=int, default=100000)
    parser.add_argument("--teacher-examples", type=int, default=20000)
    parser.add_argument("--teacher-repeat", type=int, default=1)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    rows = []
    real_examples = 0
    real_count = 0
    for row in read_jsonl(args.real):
        if args.real_pairs and real_count >= args.real_pairs:
            break
        rows.append({"input_text": f"<to_es> {row['en']}", "target_text": row["es"], "kind": "real", "direction": "en-es"})
        rows.append({"input_text": f"<to_en> {row['es']}", "target_text": row["en"], "kind": "real", "direction": "es-en"})
        real_examples += 2
        real_count += 1

    teacher_count = 0
    for row in read_jsonl(args.teacher):
        if args.teacher_examples and teacher_count >= args.teacher_examples:
            break
        teacher_row = {"input_text": row["input_text"], "target_text": row["target_text"], "kind": "teacher", "direction": row.get("direction")}
        for _ in range(max(1, args.teacher_repeat)):
            rows.append(dict(teacher_row))
        teacher_count += 1

    random.Random(args.seed).shuffle(rows)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print({"output": str(out), "examples": len(rows), "teacher_examples": teacher_count, "teacher_rows_after_repeat": len(rows) - real_examples, "real_examples": real_examples})


if __name__ == "__main__":
    main()
