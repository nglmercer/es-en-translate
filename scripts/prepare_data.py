#!/usr/bin/env python3
import argparse
import hashlib
import json
import re
from pathlib import Path

from datasets import load_dataset

WS_RE = re.compile(r"\s+")


def norm(text):
    return WS_RE.sub(" ", text.strip())


def pair_key(en, es):
    raw = (en.lower() + "\x1f" + es.lower()).encode("utf-8")
    return hashlib.blake2b(raw, digest_size=16).hexdigest()


def clean_rows(ds, max_chars=1024, max_ratio=2.5, dedup=True):
    rows = []
    seen = set()
    skipped = 0
    for item in ds:
        tr = item["translation"]
        en = norm(tr.get("en", ""))
        es = norm(tr.get("es", ""))
        if not en or not es:
            skipped += 1
            continue
        if len(en) > max_chars or len(es) > max_chars:
            skipped += 1
            continue
        ratio = max(len(en) / max(1, len(es)), len(es) / max(1, len(en)))
        if ratio > max_ratio:
            skipped += 1
            continue
        key = pair_key(en, es)
        if dedup and key in seen:
            skipped += 1
            continue
        seen.add(key)
        rows.append({"en": en, "es": es})
    return rows, skipped


def write_jsonl(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="data")
    parser.add_argument("--max-train", type=int, default=1_000_000)
    parser.add_argument("--max-chars", type=int, default=1024)
    parser.add_argument("--tokenizer-sample", type=int, default=250_000)
    args = parser.parse_args()

    out = Path(args.out)
    ds = load_dataset("Helsinki-NLP/opus-100", "en-es")

    for split in ["train", "validation", "test"]:
        rows, skipped = clean_rows(ds[split], max_chars=args.max_chars, dedup=(split == "train"))
        if split == "train":
            rows = rows[: args.max_train]
        write_jsonl(out / f"{split}.jsonl", rows)
        print(f"{split}: kept={len(rows)} skipped={skipped}")

    train_rows = []
    with (out / "train.jsonl").open(encoding="utf-8") as f:
        for line in f:
            if len(train_rows) >= args.tokenizer_sample:
                break
            train_rows.append(json.loads(line))

    tok_path = out / "tokenizer_corpus.txt"
    with tok_path.open("w", encoding="utf-8") as f:
        for row in train_rows:
            f.write(row["en"] + "\n")
            f.write(row["es"] + "\n")
    print(f"tokenizer corpus: {tok_path} lines={2 * len(train_rows)}")


if __name__ == "__main__":
    main()
