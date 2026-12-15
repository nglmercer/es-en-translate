#!/usr/bin/env python3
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


def valid_output(text, source, max_ratio=3.0):
    if not text:
        return False
    if len(text) > max(32, len(source) * max_ratio):
        return False
    lowered = text.lower()
    return not lowered.startswith(("translate the following", "translation:"))


def load_rows(path, max_pairs):
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            rows.append(json.loads(line))
            if max_pairs and len(rows) >= max_pairs:
                break
    return rows


def existing_progress(path):
    done = set()
    if not Path(path).exists():
        return done
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                key = json.loads(line).get("task_key")
                if key:
                    done.add(key)
            except json.JSONDecodeError:
                pass
    return done


def batched(items, size):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="models/hy-mt3-1.8b-hf")
    parser.add_argument("--input", default="data/train_sample10k.jsonl")
    parser.add_argument("--output", default="data/teacher_directional.jsonl")
    parser.add_argument("--teacher-name", default="hy-mt3-1.8b")
    parser.add_argument("--max-pairs", type=int, default=10000)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--max-new-tokens", type=int, default=128)
    parser.add_argument("--max-ratio", type=float, default=3.0)
    parser.add_argument("--log-every", type=int, default=500)
    args = parser.parse_args()

    rows = load_rows(args.input, args.max_pairs)
    tasks = []
    for idx, row in enumerate(rows):
        tasks.append((idx, "en-es", row["en"]))
        tasks.append((idx, "es-en", row["es"]))
    done_keys = existing_progress(args.output)
    tasks = [item for item in tasks if f"{item[0]}:{item[1]}" not in done_keys]
    tasks.sort(key=lambda item: len(item[2]))
    print({"remaining": len(tasks), "completed": len(done_keys)}, flush=True)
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

    stats = {"done": 0, "written": 0, "invalid": 0}
    mode = "a" if done_keys else "w"
    start = time.time()
    with open(args.output, mode, encoding="utf-8") as out_file:
        for batch in batched(tasks, args.batch_size):
            prompts = []
            for idx, direction, source in batch:
                target_lang = "Spanish" if direction == "en-es" else "English"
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
                    num_beams=1,
                    use_cache=True,
                )
            new_tokens = generated[:, enc["input_ids"].shape[1] :]
            texts = tokenizer.batch_decode(new_tokens, skip_special_tokens=True)
            for (idx, direction, source), raw in zip(batch, texts):
                text = clean(raw)
                if valid_output(text, source, args.max_ratio):
                    tag = "<to_es>" if direction == "en-es" else "<to_en>"
                    row = {
                        "input_text": f"{tag} {source}",
                        "target_text": text,
                        "direction": direction,
                        "teacher": args.teacher_name,
                        "task_key": f"{idx}:{direction}",
                    }
                    out_file.write(json.dumps(row, ensure_ascii=False) + "\n")
                    stats["written"] += 1
                else:
                    stats["invalid"] += 1
                stats["done"] += 1
            if stats["done"] % args.log_every < args.batch_size:
                out_file.flush()
                rate = stats["done"] / max(time.time() - start, 1e-9)
                print(json.dumps({**stats, "rows_per_second": round(rate, 2)}, ensure_ascii=False), flush=True)
    print(json.dumps({**stats, "seconds": round(time.time() - start, 2)}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
