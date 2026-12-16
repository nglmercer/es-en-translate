#!/usr/bin/env python3
"""Select teacher hypotheses with reference-free COMET-QE and emit parallel data."""

import argparse
import json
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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--direction", choices=["en-es", "es-en"], required=True)
    parser.add_argument("--model", default="Unbabel/wmt20-comet-qe-da")
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--gpus", type=int, default=1)
    parser.add_argument("--hypotheses-per-input", type=int, default=1)
    parser.add_argument("--max-rows", type=int, default=None)
    args = parser.parse_args()

    from comet import download_model, load_from_checkpoint

    rows = read_jsonl(args.input)
    if args.max_rows:
        rows = rows[:args.max_rows]
    payload = []
    for row in rows:
        if args.direction == "en-es":
            payload.append({"src": row["source_text"], "mt": row["target_text"]})
        else:
            payload.append({"src": row["source_text"], "mt": row["target_text"]})

    model = load_from_checkpoint(download_model(args.model))
    prediction = model.predict(payload, batch_size=args.batch_size, gpus=args.gpus)
    scores = prediction.scores if hasattr(prediction, "scores") else prediction[0]

    grouped = defaultdict(list)
    for row, score in zip(rows, scores):
        row = dict(row)
        row["qe_score"] = float(score)
        grouped[row["task_key"]].append(row)

    output = []
    for key in sorted(grouped):
        ranked = sorted(grouped[key], key=lambda x: x["qe_score"], reverse=True)
        seen = set()
        used = 0
        for hyp in ranked:
            if hyp["target_text"] in seen:
                continue
            seen.add(hyp["target_text"])
            if args.direction == "en-es":
                out = {"en": hyp["source_text"], "es": hyp["target_text"]}
            else:
                out = {"es": hyp["source_text"], "en": hyp["target_text"]}
            out["qe_score"] = round(hyp["qe_score"], 6)
            output.append(out)
            used += 1
            if used >= args.hypotheses_per_input:
                break

    with open(args.output, "w", encoding="utf-8") as f:
        for row in output:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps({
        "input_hypotheses": len(rows),
        "inputs": len(grouped),
        "output_rows": len(output),
        "score_min": round(float(min(scores)), 4) if len(scores) else None,
        "score_max": round(float(max(scores)), 4) if len(scores) else None,
    }, indent=2))


if __name__ == "__main__":
    main()
