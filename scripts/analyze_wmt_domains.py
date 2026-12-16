#!/usr/bin/env python3
"""Analyze WMT sample outputs by domain and source-length bucket."""

import argparse
import json
import collections

import sacrebleu
from transformers import AutoTokenizer


def load_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def score(rows):
    if not rows:
        return None
    return round(sacrebleu.corpus_bleu([x["hypothesis"] for x in rows], [[x["reference"] for x in rows]]).score, 2)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--test-file", required=True)
    parser.add_argument("--samples", action="append", required=True, help="name=path")
    parser.add_argument("--tokenizer", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()

    source_rows = load_jsonl(args.test_file)
    tokenizer = AutoTokenizer.from_pretrained(args.tokenizer)
    lengths = [len(tokenizer(row["en"], add_special_tokens=False).input_ids) for row in source_rows]
    bins = [(0, 48), (49, 96), (97, 128), (129, 256)]
    result = {}

    for spec in args.samples:
        name, path = spec.split("=", 1)
        samples = load_jsonl(path)
        model_result = {}
        for direction in ["en-es", "es-en"]:
            directional = [x for x in samples if x["direction"] == direction]
            domain_groups = collections.defaultdict(list)
            length_groups = collections.defaultdict(list)
            for idx, row in enumerate(directional[:len(source_rows)]):
                domain_groups[source_rows[idx].get("domain", "unknown")].append(row)
                size = lengths[idx]
                for lo, hi in bins:
                    if lo <= size <= hi:
                        length_groups[f"{lo}-{hi}"].append(row)
                        break
            model_result[direction] = {
                "domains": {domain: {"bleu": score(rows), "n": len(rows)} for domain, rows in sorted(domain_groups.items())},
                "length_bins": {bucket: {"bleu": score(rows), "n": len(rows)} for bucket, rows in length_groups.items()},
            }
        result[name] = model_result

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
