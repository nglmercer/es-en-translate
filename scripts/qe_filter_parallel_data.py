#!/usr/bin/env python3
"""Score and filter EN-ES parallel data with COMET-QE.

Uses a reference-free COMET Kiwi model. The default output keeps the top fraction
per direction-agnostic pair while preserving row order.
"""

import argparse
import json


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def write_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--scores-output", default=None)
    parser.add_argument("--model", default="Unbabel/wmt20-comet-qe-da")
    parser.add_argument("--direction", choices=["en-es", "es-en"], required=True)
    parser.add_argument("--keep-fraction", type=float, default=0.9)
    parser.add_argument("--max-rows", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--gpus", type=int, default=1)
    args = parser.parse_args()

    from comet import download_model, load_from_checkpoint

    rows = read_jsonl(args.input)
    if args.max_rows:
        rows = rows[:args.max_rows]
    source_key = "en" if args.direction == "en-es" else "es"
    target_key = "es" if args.direction == "en-es" else "en"
    payload = [{"src": row[source_key], "mt": row[target_key]} for row in rows]

    model_path = download_model(args.model)
    model = load_from_checkpoint(model_path)
    prediction = model.predict(payload, batch_size=args.batch_size, gpus=args.gpus)
    scores = prediction.scores if hasattr(prediction, "scores") else prediction[0]

    ranked = sorted(range(len(rows)), key=lambda i: scores[i], reverse=True)
    keep_count = max(1, int(len(rows) * args.keep_fraction))
    keep = set(ranked[:keep_count])
    kept_rows = []
    scored_rows = []
    for idx, row in enumerate(rows):
        scored = dict(row)
        scored["qe_score"] = round(float(scores[idx]), 6)
        scored_rows.append(scored)
        if idx in keep:
            kept_rows.append(row)

    write_jsonl(args.output, kept_rows)
    if args.scores_output:
        write_jsonl(args.scores_output, scored_rows)
    print(json.dumps({
        "input": len(rows),
        "kept": len(kept_rows),
        "dropped": len(rows) - len(kept_rows),
        "score_min": round(float(min(scores)), 4),
        "score_max": round(float(max(scores)), 4),
    }, indent=2))


if __name__ == "__main__":
    main()
