#!/usr/bin/env python3
"""Prepare domain-directed EN-ES training data from OPUS Moses zips.

Creates coherent multi-sentence chunks inside document boundaries for TED/Books,
then mixes them with general-domain data and optional random multi-sentence
resampling. The output is JSONL with `en` and `es` fields.
"""

import argparse
import json
import random
import re
import zipfile
from pathlib import Path

NOISE_RE = re.compile(r"^\((laughter|applause|music|video|audio)\)\s*$", re.I)


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def clean_pair(en, es):
    en = " ".join(en.strip().split())
    es = " ".join(es.strip().split())
    if not en or not es or NOISE_RE.match(en) or NOISE_RE.match(es):
        return None
    return {"en": en, "es": es}


def aligned_rows(zip_path, prefix):
    with zipfile.ZipFile(zip_path) as z:
        en_lines = z.open(prefix + ".en")
        es_lines = z.open(prefix + ".es")
        return [x for x in (
            clean_pair(a.decode("utf-8", errors="ignore"), b.decode("utf-8", errors="ignore"))
            for a, b in zip(en_lines, es_lines)
        ) if x]


def ted_documents(zip_path, prefix):
    docs = []
    current = []
    with zipfile.ZipFile(zip_path) as z:
        en_lines = z.open(prefix + ".en")
        es_lines = z.open(prefix + ".es")
        for a, b in zip(en_lines, es_lines):
            a = a.decode("utf-8", errors="ignore").strip()
            b = b.decode("utf-8", errors="ignore").strip()
            if not a and not b:
                if current:
                    docs.append(current)
                    current = []
                continue
            pair = clean_pair(a, b)
            if pair:
                current.append(pair)
    if current:
        docs.append(current)
    return docs


def books_documents(zip_path, prefix):
    docs = {}
    order = []
    rows = aligned_rows(zip_path, prefix)
    with zipfile.ZipFile(zip_path) as z:
        ids = [line.decode("utf-8", errors="ignore").split("\t") for line in z.open(prefix + ".ids")]
    for row, parts in zip(rows, ids):
        doc = parts[0] if parts else "unknown"
        if doc not in docs:
            docs[doc] = []
            order.append(doc)
        docs[doc].append(row)
    return [docs[x] for x in order]


def chunk_document(doc, min_segments=3, max_segments=5, max_words=180):
    chunks = []
    i = 0
    while i < len(doc):
        remaining = len(doc) - i
        count = min(max_segments, remaining)
        # Prefer multi-sentence chunks, but keep a final short tail as a single pair.
        if count > min_segments:
            count = min_segments + (i + count) % (max_segments - min_segments + 1)
            count = min(count, remaining)
        pieces = doc[i:i + count]
        row = {
            "en": " ".join(x["en"] for x in pieces),
            "es": " ".join(x["es"] for x in pieces),
        }
        if len(row["en"].split()) <= max_words and len(row["es"].split()) <= max_words:
            chunks.append(row)
        i += count
    return chunks


def flatten_chunks(docs, min_segments, max_segments, max_words):
    rows = []
    for doc in docs:
        rows.extend(chunk_document(doc, min_segments, max_segments, max_words))
    return rows


def random_concat(rows, count, rng, max_words=180):
    pool = [r for r in rows if 5 <= len(r["en"].split()) <= 80 and 5 <= len(r["es"].split()) <= 90]
    output = []
    while len(output) < count:
        n = rng.choice([3, 3, 4, 4, 5])
        pieces = rng.sample(pool, n)
        row = {
            "en": " ".join(x["en"] for x in pieces),
            "es": " ".join(x["es"] for x in pieces),
        }
        if len(row["en"].split()) <= max_words and len(row["es"].split()) <= max_words:
            output.append(row)
    return output


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--general-input", required=True)
    parser.add_argument("--ted-zip", required=True)
    parser.add_argument("--books-zip", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--seed", type=int, default=44)
    parser.add_argument("--general-count", type=int, default=12000)
    parser.add_argument("--random-msr-count", type=int, default=3000)
    parser.add_argument("--ted-count", type=int, default=6000)
    parser.add_argument("--books-count", type=int, default=6000)
    parser.add_argument("--single-count", type=int, default=3000)
    parser.add_argument("--max-chunk-words", type=int, default=180)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    general = read_jsonl(args.general_input)
    general_rows = rng.sample(general, min(args.general_count, len(general)))
    msr_rows = random_concat(general, args.random_msr_count, rng)

    ted_docs = ted_documents(args.ted_zip, "TED2020.en-es")
    book_docs = books_documents(args.books_zip, "Books.en-es")
    ted_chunks = flatten_chunks(ted_docs, 3, 5, args.max_chunk_words)
    book_chunks = flatten_chunks(book_docs, 3, 5, args.max_chunk_words)
    rng.shuffle(ted_chunks)
    rng.shuffle(book_chunks)
    ted_rows = ted_chunks[:args.ted_count]
    book_rows = book_chunks[:args.books_count]

    single_pool = [row for doc in ted_docs + book_docs for row in doc]
    single_rows = rng.sample(single_pool, min(args.single_count, len(single_pool)))

    output = general_rows + msr_rows + ted_rows + book_rows + single_rows
    rng.shuffle(output)
    write_jsonl(args.output, output)

    stats = {
        "output": str(Path(args.output)),
        "rows": len(output),
        "general": len(general_rows),
        "random_msr": len(msr_rows),
        "ted_chunks": len(ted_rows),
        "book_chunks": len(book_rows),
        "singles": len(single_rows),
        "ted_documents": len(ted_docs),
        "book_documents": len(book_docs),
    }
    print(json.dumps(stats, indent=2))


if __name__ == "__main__":
    main()
