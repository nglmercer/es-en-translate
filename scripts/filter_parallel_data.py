#!/usr/bin/env python3
"""Fast deterministic filtering and deduplication for EN-ES parallel JSONL data.

This is a lightweight first-pass filter. It removes empty/noisy pairs, extreme
length ratios, exact duplicates and copy-overlap rows. It does not replace QE
scoring, but it is safe to run before more expensive COMET/QE filtering.
"""

import argparse
import json
import re
from collections import Counter

HTML_RE = re.compile(r"<[^>]+>")
SPACE_RE = re.compile(r"\s+")


def clean(text):
    text = HTML_RE.sub(" ", text)
    return SPACE_RE.sub(" ", text).strip()


def alpha_ratio(text):
    if not text:
        return 0.0
    return sum(ch.isalpha() for ch in text) / len(text)


def overlap_ratio(source, target):
    src = set(source.lower().split())
    tgt = set(target.lower().split())
    if len(src) < 4 or len(tgt) < 4:
        return 0.0
    return len(src & tgt) / max(1, min(len(src), len(tgt)))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--min-words", type=int, default=2)
    parser.add_argument("--max-words", type=int, default=220)
    parser.add_argument("--min-length-ratio", type=float, default=0.45)
    parser.add_argument("--max-length-ratio", type=float, default=2.2)
    parser.add_argument("--min-alpha-ratio", type=float, default=0.45)
    parser.add_argument("--max-overlap", type=float, default=0.82)
    args = parser.parse_args()

    seen = set()
    kept = []
    dropped = Counter()
    with open(args.input, encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            en = clean(row.get("en", ""))
            es = clean(row.get("es", ""))
            en_words = len(en.split())
            es_words = len(es.split())
            if not en or not es:
                dropped["empty"] += 1
                continue
            if not (args.min_words <= en_words <= args.max_words and args.min_words <= es_words <= args.max_words):
                dropped["length"] += 1
                continue
            ratio = en_words / max(es_words, 1)
            if not (args.min_length_ratio <= ratio <= args.max_length_ratio):
                dropped["length_ratio"] += 1
                continue
            if min(alpha_ratio(en), alpha_ratio(es)) < args.min_alpha_ratio:
                dropped["alpha_ratio"] += 1
                continue
            if overlap_ratio(en, es) > args.max_overlap:
                dropped["copy_overlap"] += 1
                continue
            key = (en.lower(), es.lower())
            if key in seen:
                dropped["duplicate"] += 1
                continue
            seen.add(key)
            kept.append({"en": en, "es": es})

    with open(args.output, "w", encoding="utf-8") as f:
        for row in kept:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({"input": len(kept) + sum(dropped.values()), "kept": len(kept), "dropped": dict(dropped)}, indent=2))


if __name__ == "__main__":
    main()
