#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

import sacrebleu
import torch
from datasets import load_dataset
from transformers import AutoTokenizer, MarianMTModel, PreTrainedTokenizerFast


def batched(items, size):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def generate_direction(model, tokenizer, rows, direction, batch_size, max_len, max_new_tokens, device, beam_size, use_tags=True):
    tag = "<to_es>" if direction == "en-es" else "<to_en>"
    source_key = "en" if direction == "en-es" else "es"
    target_key = "es" if direction == "en-es" else "en"
    sources = [f"{tag} {row[source_key]}" if use_tags else row[source_key] for row in rows]
    refs = [row[target_key] for row in rows]
    hyps = []
    model.eval()
    with torch.no_grad():
        for batch in batched(sources, batch_size):
            enc = tokenizer(batch, return_tensors="pt", padding=True, truncation=True, max_length=max_len, add_special_tokens=False)
            input_ids = enc["input_ids"].to(device)
            attention_mask = enc["attention_mask"].to(device)
            eos = torch.full((input_ids.shape[0], 1), tokenizer.eos_token_id, dtype=input_ids.dtype, device=device)
            input_ids = torch.cat([input_ids, eos], dim=1)
            attention_mask = torch.cat([attention_mask, torch.ones_like(eos)], dim=1)
            out = model.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                max_new_tokens=max_new_tokens,
                num_beams=beam_size,
                no_repeat_ngram_size=3,
            )
            hyps.extend(tokenizer.batch_decode(out, skip_special_tokens=True))
    return hyps, refs


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--tokenizer", default="tokenizer")
    parser.add_argument("--test-file", default="data/test.jsonl")
    parser.add_argument("--out", default=None)
    parser.add_argument("--max-samples", type=int, default=500)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--max-len", type=int, default=160)
    parser.add_argument("--max-new-tokens", type=int, default=160)
    parser.add_argument("--beam-size", type=int, default=4)
    parser.add_argument("--no-tags", action="store_true")
    parser.add_argument("--direction", choices=["en-es", "es-en"], default=None)
    args = parser.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    try:
        tokenizer = PreTrainedTokenizerFast.from_pretrained(args.tokenizer)
    except Exception:
        tokenizer = AutoTokenizer.from_pretrained(args.tokenizer)
    model = MarianMTModel.from_pretrained(args.model).to(device)
    ds = load_dataset("json", data_files=args.test_file, split="train")
    rows = list(ds.select(range(min(args.max_samples, len(ds)))))

    result = {}
    output_rows = []
    directions = [args.direction] if args.direction else ["en-es", "es-en"]
    for direction in directions:
        hyps, refs = generate_direction(
            model, tokenizer, rows, direction, args.batch_size, args.max_len, args.max_new_tokens, device, args.beam_size, not args.no_tags
        )
        bleu = sacrebleu.corpus_bleu(hyps, [refs])
        chrf = sacrebleu.corpus_chrf(hyps, [refs])
        result[direction] = {"bleu": round(bleu.score, 2), "chrf++": round(chrf.score, 2), "n": len(rows)}
        for row, hyp, ref in zip(rows, hyps, refs):
            output_rows.append({"direction": direction, "source": row["en"] if direction == "en-es" else row["es"], "hypothesis": hyp, "reference": ref})

    out = Path(args.out) if args.out else Path(args.model) / "evaluation.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    with (out.parent / "evaluation_samples.jsonl").open("w", encoding="utf-8") as f:
        for row in output_rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print(f"written {out}")


if __name__ == "__main__":
    main()
