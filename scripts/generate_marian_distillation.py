#!/usr/bin/env python3
import argparse
import json
import re
import time
from pathlib import Path

import torch
from transformers import AutoTokenizer, MarianMTModel

WS_RE = re.compile(r"\s+")


def clean(text):
    return WS_RE.sub(" ", text.strip())


def batched(items, size):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def load_rows(path, max_pairs):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
            if max_pairs and len(rows) >= max_pairs:
                break
    return rows


def generate_direction(model, tokenizer, rows, direction, source_prefix, batch_size, max_len, beams, out_file):
    source_key = "en" if direction == "en-es" else "es"
    indexed = sorted(enumerate(rows), key=lambda item: len(item[1][source_key]))
    outputs = [None] * len(rows)
    start = time.time()
    done = 0
    for batch in batched(indexed, batch_size):
        sources = []
        for _, row in batch:
            text = row[source_key]
            if source_prefix:
                text = f"{source_prefix} {text}"
            sources.append(text)
        enc = tokenizer(sources, return_tensors="pt", padding=True, truncation=True, max_length=max_len)
        enc = {key: value.to("cuda") for key, value in enc.items()}
        with torch.inference_mode():
            generated = model.generate(
                **enc,
                max_length=max_len,
                num_beams=beams,
                do_sample=False,
                use_cache=True,
            )
        texts = tokenizer.batch_decode(generated, skip_special_tokens=True)
        for (original_idx, _), text in zip(batch, texts):
            outputs[original_idx] = clean(text)
        done += len(batch)
        if done % (batch_size * 20) < batch_size:
            out_file.flush()
            print(json.dumps({"direction": direction, "done": done, "rows_per_second": round(done / max(time.time() - start, 1e-9), 2)}), flush=True)
    elapsed = time.time() - start
    print(json.dumps({"direction": direction, "done": done, "seconds": round(elapsed, 2), "rows_per_second": round(done / max(elapsed, 1e-9), 2)}), flush=True)
    return outputs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--en-es-model", default="runs/big-ft-en-es/final")
    parser.add_argument("--es-en-model", default="runs/big-ft-es-en/final")
    parser.add_argument("--input", default="data/train_shuffled.jsonl")
    parser.add_argument("--output", default="data/base_distill.jsonl")
    parser.add_argument("--max-pairs", type=int, default=30000)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--max-len", type=int, default=64)
    parser.add_argument("--beams", type=int, default=2)
    args = parser.parse_args()

    rows = load_rows(args.input, args.max_pairs)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as out_file:
        for direction, model_path, source_prefix in [
            ("en-es", args.en_es_model, ">>spa<<"),
            ("es-en", args.es_en_model, None),
        ]:
            tokenizer = AutoTokenizer.from_pretrained(model_path)
            model = MarianMTModel.from_pretrained(model_path, torch_dtype=torch.float16).cuda()
            model.eval()
            outputs = generate_direction(model, tokenizer, rows, direction, source_prefix, args.batch_size, args.max_len, args.beams, out_file)
            for row, target in zip(rows, outputs):
                if direction == "en-es":
                    out = {"en": row["en"], "es": target, "direction": direction, "teacher": "base"}
                else:
                    out = {"en": target, "es": row["es"], "direction": direction, "teacher": "base"}
                out_file.write(json.dumps(out, ensure_ascii=False) + "\n")
            del model
            torch.cuda.empty_cache()
    print(f"written {output_path}")


if __name__ == "__main__":
    main()
