#!/usr/bin/env python3
"""Deterministic degenerate-output filtering for teacher hypotheses."""

import argparse
import json
import re
from collections import Counter

SPACE_RE = re.compile(r"\s+")


def repeated_char_run(text):
    best = 1
    current = 1
    for a, b in zip(text, text[1:]):
        if a == b and not a.isalpha():
            current += 1
            best = max(best, current)
        else:
            current = 1
    return best


def repeated_token_run(words):
    best = 1
    current = 1
    for a, b in zip(words, words[1:]):
        if a.lower() == b.lower():
            current += 1
            best = max(best, current)
        else:
            current = 1
    return best


def overlap_ratio(source, target):
    src = set(source.lower().split())
    tgt = set(target.lower().split())
    if len(src) < 4 or len(tgt) < 4:
        return 0.0
    return len(src & tgt) / max(1, min(len(src), len(tgt)))


def degenerate(source, target):
    target = SPACE_RE.sub(" ", target.strip())
    words = target.split()
    if not target or "\ufffd" in target:
        return "empty_or_replacement"
    if repeated_char_run(target) >= 8:
        return "repeated_punctuation"
    if repeated_token_run(words) >= 5:
        return "repeated_tokens"
    if len(words) >= 12 and len(set(w.lower() for w in words)) / len(words) < 0.18:
        return "low_unique_ratio"
    if len(target) > max(64, len(source) * 3.2):
        return "too_long"
    if overlap_ratio(source, target) > 0.86:
        return "copy_overlap"
    return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--direction", choices=["en-es", "es-en"], required=True)
    parser.add_argument("--hypotheses-per-input", type=int, default=2)
    args = parser.parse_args()

    grouped = {}
    order = []
    dropped = Counter()
    total = 0
    with open(args.input, encoding="utf-8") as f:
        for line in f:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                dropped["malformed_json"] += 1
                continue
            total += 1
            reason = degenerate(row["source_text"], row["target_text"])
            if reason:
                dropped[reason] += 1
                continue
            key = row["task_key"]
            if key not in grouped:
                grouped[key] = []
                order.append(key)
            grouped[key].append(row)

    rows = []
    for key in order:
        seen = set()
        used = 0
        for hyp in sorted(grouped[key], key=lambda x: x.get("hypothesis_rank", 0)):
            if hyp["target_text"] in seen:
                continue
            seen.add(hyp["target_text"])
            if args.direction == "en-es":
                out = {"en": hyp["source_text"], "es": hyp["target_text"]}
            else:
                out = {"es": hyp["source_text"], "en": hyp["target_text"]}
            rows.append(out)
            used += 1
            if used >= args.hypotheses_per_input:
                break

    with open(args.output, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({"input": total, "kept": len(rows), "inputs": len(grouped), "dropped": dict(dropped)}, indent=2))


if __name__ == "__main__":
    main()
