#!/usr/bin/env python3
"""Sample clean monolingual social-text inputs for teacher distillation."""

import argparse
import json
import re
from collections import OrderedDict

from datasets import load_dataset

URL_RE = re.compile(r"https?://\S+|www\.\S+")
SPACE_RE = re.compile(r"\s+")


def clean_text(text):
    text = URL_RE.sub("", str(text))
    text = SPACE_RE.sub(" ", text).strip()
    return text


def usable(text, min_words=5, max_words=80):
    if not (min_words <= len(text.split()) <= max_words):
        return False
    letters = sum(ch.isalpha() for ch in text)
    if letters < max(8, len(text) * 0.45):
        return False
    lowered = text.lower()
    if lowered.startswith(("rt @", "shares no la verdad")):
        return False
    return True


def add_rows(rows, text, seen, limit, min_words, max_words):
    text = clean_text(text)
    if not usable(text, min_words, max_words):
        return False
    key = text.lower()
    if key in seen:
        return False
    seen[key] = True
    rows.append({"text": text})
    return len(rows) >= limit


def sample_english(limit, scan_limit, min_words, max_words):
    rows = []
    seen = OrderedDict()
    ds = load_dataset("bdanko/sentiment140", split="train", streaming=True)
    for idx, row in enumerate(ds):
        if idx >= scan_limit or len(rows) >= limit:
            break
        add_rows(rows, row.get("text", ""), seen, limit, min_words, max_words)
    return rows


def sample_spanish(limit, scan_limit, min_words, max_words):
    rows = []
    seen = OrderedDict()
    ds = load_dataset("pysentimiento/spanish-tweets-small", split="train", streaming=True)
    for idx, row in enumerate(ds):
        if idx >= scan_limit or len(rows) >= limit:
            break
        add_rows(rows, row.get("text", ""), seen, limit, min_words, max_words)
    return rows


def write(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--en-output", required=True)
    parser.add_argument("--es-output", required=True)
    parser.add_argument("--count", type=int, default=5000)
    parser.add_argument("--scan-limit", type=int, default=50000)
    parser.add_argument("--min-words", type=int, default=5)
    parser.add_argument("--max-words", type=int, default=80)
    args = parser.parse_args()

    en = sample_english(args.count, args.scan_limit, args.min_words, args.max_words)
    es = sample_spanish(args.count, args.scan_limit, args.min_words, args.max_words)
    write(args.en_output, en)
    write(args.es_output, es)
    print(json.dumps({"english": len(en), "spanish": len(es)}, indent=2))


if __name__ == "__main__":
    main()
