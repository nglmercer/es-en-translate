#!/usr/bin/env python3
import argparse
import json
import re
import time
from pathlib import Path

import sacrebleu
import torch
from datasets import load_dataset
from transformers import AutoModelForCausalLM, AutoTokenizer

WS_RE = re.compile(r"\s+")


def clean(text):
    return WS_RE.sub(" ", text.strip())


def prompt_for(source, target_lang):
    return (
        f"Translate the following text into {target_lang}. "
        "Note that you should only output the translated result without any additional explanation:\n\n"
        f"{source}"
    )


def batched(items, size):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def evaluate_direction(model, tokenizer, rows, direction, batch_size, max_new_tokens):
    source_key = "en" if direction == "en-es" else "es"
    target_key = "es" if direction == "en-es" else "en"
    target_lang = "Spanish" if direction == "en-es" else "English"
    indexed = sorted(enumerate(rows), key=lambda item: len(item[1][source_key]))
    ordered_hyps = []
    start = time.time()
    for batch in batched(indexed, batch_size):
        prompts = []
        for _, row in batch:
            messages = [{"role": "user", "content": prompt_for(row[source_key], target_lang)}]
            prompts.append(tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=False))
        enc = tokenizer(prompts, return_tensors="pt", padding=True, add_special_tokens=False)
        enc.pop("token_type_ids", None)
        enc = enc.to("cuda")
        with torch.inference_mode():
            generated = model.generate(
                **enc,
                max_new_tokens=max_new_tokens,
                do_sample=False,
                num_beams=1,
                use_cache=True,
            )
        new_tokens = generated[:, enc["input_ids"].shape[1] :]
        texts = tokenizer.batch_decode(new_tokens, skip_special_tokens=True)
        ordered_hyps.extend(clean(text) for text in texts)
    elapsed = time.time() - start
    hyps = [None] * len(rows)
    refs = [None] * len(rows)
    for (original_idx, row), hyp in zip(indexed, ordered_hyps):
        hyps[original_idx] = hyp
        refs[original_idx] = row[target_key]
    bleu = sacrebleu.corpus_bleu(hyps, [refs])
    chrf = sacrebleu.corpus_chrf(hyps, [refs])
    return {
        "bleu": round(bleu.score, 2),
        "chrf++": round(chrf.score, 2),
        "n": len(rows),
        "seconds": round(elapsed, 2),
        "sentences_per_second_gpu_fp16": round(len(rows) / max(elapsed, 1e-9), 2),
    }, [
        {"direction": direction, "source": row[source_key], "hypothesis": hyp, "reference": ref}
        for row, hyp, ref in zip(rows, hyps, refs)
    ]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="models/hy-mt3-1.8b-hf")
    parser.add_argument("--test-file", default="data/test.jsonl")
    parser.add_argument("--out", required=True)
    parser.add_argument("--max-samples", type=int, default=300)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--max-new-tokens", type=int, default=128)
    args = parser.parse_args()

    ds = load_dataset("json", data_files=args.test_file, split="train")
    rows = list(ds.select(range(min(args.max_samples, len(ds)))))
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "left"
    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        dtype=torch.float16,
        device_map="cuda",
        attn_implementation="sdpa",
    )
    model.eval()

    result = {}
    all_samples = []
    for direction in ("en-es", "es-en"):
        metrics, samples = evaluate_direction(model, tokenizer, rows, direction, args.batch_size, args.max_new_tokens)
        result[direction] = metrics
        all_samples.extend(samples)
        print(json.dumps({direction: metrics}, ensure_ascii=False), flush=True)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    samples_path = out.with_name(out.stem + "-samples.jsonl")
    with samples_path.open("w", encoding="utf-8") as f:
        for row in all_samples:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
