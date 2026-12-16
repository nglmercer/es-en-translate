#!/usr/bin/env python3
"""Generate one or more teacher translations for monolingual social/domain text."""

import argparse
import json
import re
import time
from pathlib import Path

import torch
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


def valid_output(text, source, max_ratio):
    if not text:
        return False
    if len(text) > max(48, len(source) * max_ratio):
        return False
    lowered = text.lower()
    return not lowered.startswith(("translate the following", "translation:"))


def batched(items, size):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def existing_keys(path):
    done = set()
    if not Path(path).exists():
        return done
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                done.add(json.loads(line)["task_key"])
            except Exception:
                pass
    return done


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="models/hy-mt3-1.8b-hf")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--direction", choices=["en-es", "es-en"], required=True)
    parser.add_argument("--teacher-name", default="hy-mt3-1.8b")
    parser.add_argument("--max-inputs", type=int, default=None)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--max-new-tokens", type=int, default=160)
    parser.add_argument("--num-beams", type=int, default=4)
    parser.add_argument("--num-return-sequences", type=int, default=2)
    parser.add_argument("--max-ratio", type=float, default=3.0)
    args = parser.parse_args()

    rows = []
    with open(args.input, encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
            if args.max_inputs and len(rows) >= args.max_inputs:
                break
    done = existing_keys(args.output)
    tasks = []
    for idx, row in enumerate(rows):
        key = f"{idx}:{args.direction}"
        if key not in done:
            tasks.append((idx, key, row["text"]))
    tasks.sort(key=lambda x: len(x[2]))
    print(json.dumps({"remaining": len(tasks), "completed_keys": len(done)}, indent=2), flush=True)
    if not tasks:
        return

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

    target_lang = "Spanish" if args.direction == "en-es" else "English"
    stats = {"inputs": 0, "written": 0, "invalid": 0}
    start = time.time()
    mode = "a" if done else "w"
    with open(args.output, mode, encoding="utf-8") as out:
        for batch in batched(tasks, args.batch_size):
            prompts = []
            for _, _, source in batch:
                messages = [{"role": "user", "content": prompt_for(source, target_lang)}]
                prompts.append(tokenizer.apply_chat_template(messages, add_generation_prompt=True, tokenize=False))
            enc = tokenizer(prompts, return_tensors="pt", padding=True, add_special_tokens=False)
            enc.pop("token_type_ids", None)
            enc = enc.to("cuda")
            with torch.inference_mode():
                generated = model.generate(
                    **enc,
                    max_new_tokens=args.max_new_tokens,
                    do_sample=False,
                    num_beams=args.num_beams,
                    num_return_sequences=args.num_return_sequences,
                    early_stopping=True,
                    use_cache=True,
                )
            new_tokens = generated[:, enc["input_ids"].shape[1]:]
            texts = tokenizer.batch_decode(new_tokens, skip_special_tokens=True)
            for batch_idx, (idx, key, source) in enumerate(batch):
                for rank in range(args.num_return_sequences):
                    raw = texts[batch_idx * args.num_return_sequences + rank]
                    text = clean(raw)
                    if valid_output(text, source, args.max_ratio):
                        out.write(json.dumps({
                            "source_text": source,
                            "target_text": text,
                            "direction": args.direction,
                            "teacher": args.teacher_name,
                            "task_key": key,
                            "input_index": idx,
                            "hypothesis_rank": rank,
                        }, ensure_ascii=False) + "\n")
                        stats["written"] += 1
                    else:
                        stats["invalid"] += 1
                stats["inputs"] += 1
            out.flush()
            rate = stats["inputs"] / max(time.time() - start, 1e-9)
            print(json.dumps({**stats, "inputs_per_second": round(rate, 2)}, ensure_ascii=False), flush=True)
    print(json.dumps({**stats, "seconds": round(time.time() - start, 2)}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
