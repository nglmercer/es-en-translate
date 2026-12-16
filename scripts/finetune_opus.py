#!/usr/bin/env python3
import argparse
import json
import random
import time
from pathlib import Path

import numpy as np
import torch
from datasets import load_dataset
from transformers import (
    AutoTokenizer,
    DataCollatorForSeq2Seq,
    MarianMTModel,
    Trainer,
    TrainingArguments,
)


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--direction", choices=["en-es", "es-en"], required=True)
    parser.add_argument("--source-prefix", default=None)
    parser.add_argument("--train-file", default="data/train.jsonl")
    parser.add_argument("--valid-file", default="data/validation.jsonl")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--max-pairs", type=int, default=100000)
    parser.add_argument("--max-valid-pairs", type=int, default=1000)
    parser.add_argument("--max-len", type=int, default=64)
    parser.add_argument("--max-steps", type=int, default=1000)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--eval-batch-size", type=int, default=64)
    parser.add_argument("--lr", type=float, default=3e-5)
    parser.add_argument("--warmup-steps", type=int, default=100)
    parser.add_argument("--save-steps", type=int, default=500)
    parser.add_argument("--eval-steps", type=int, default=500)
    parser.add_argument("--logging-steps", type=int, default=100)
    parser.add_argument("--num-workers", type=int, default=4)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    set_seed(args.seed)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = MarianMTModel.from_pretrained(args.model)
    source_key, target_key = ("en", "es") if args.direction == "en-es" else ("es", "en")

    train = load_dataset("json", data_files=args.train_file, split="train")
    valid = load_dataset("json", data_files=args.valid_file, split="train")
    if args.max_pairs:
        train = train.select(range(min(args.max_pairs, len(train))))
    if args.max_valid_pairs:
        valid = valid.select(range(min(args.max_valid_pairs, len(valid))))

    def tokenize(batch):
        sources = batch[source_key]
        if args.source_prefix:
            sources = [f"{args.source_prefix} {text}" for text in sources]
        targets = batch[target_key]
        model_inputs = tokenizer(sources, add_special_tokens=True, truncation=True, max_length=args.max_len)
        with tokenizer.as_target_tokenizer():
            labels = tokenizer(targets, add_special_tokens=True, truncation=True, max_length=args.max_len)
        model_inputs["labels"] = labels["input_ids"]
        model_inputs["length"] = [len(x) for x in model_inputs["input_ids"]]
        return model_inputs

    train_tok = train.map(tokenize, batched=True, batch_size=1000, remove_columns=train.column_names, num_proc=args.num_workers, desc="tokenizing train")
    valid_tok = valid.map(tokenize, batched=True, batch_size=1000, remove_columns=valid.column_names, num_proc=args.num_workers, desc="tokenizing validation")

    metadata = {
        "base_model": args.model,
        "direction": args.direction,
        "parameters": sum(p.numel() for p in model.parameters()),
        "train_examples": len(train_tok),
        "valid_examples": len(valid_tok),
        "max_len": args.max_len,
        "created_at": int(time.time()),
    }
    (out / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))

    collator = DataCollatorForSeq2Seq(tokenizer=tokenizer, model=model, padding=True, label_pad_token_id=-100)
    train_args = TrainingArguments(
        output_dir=str(out),
        overwrite_output_dir=True,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.eval_batch_size,
        gradient_accumulation_steps=1,
        max_steps=args.max_steps,
        learning_rate=args.lr,
        lr_scheduler_type="inverse_sqrt",
        warmup_steps=args.warmup_steps,
        optim="adamw_torch",
        weight_decay=0.01,
        label_smoothing_factor=0.1,
        fp16=torch.cuda.is_available(),
        logging_steps=args.logging_steps,
        eval_strategy="steps",
        eval_steps=args.eval_steps,
        save_strategy="steps",
        save_steps=args.save_steps,
        save_total_limit=2,
        save_only_model=True,
        report_to=[],
        seed=args.seed,
        dataloader_num_workers=args.num_workers,
        group_by_length=True,
        length_column_name="length",
        remove_unused_columns=True,
    )
    trainer = Trainer(model=model, args=train_args, train_dataset=train_tok, eval_dataset=valid_tok, data_collator=collator, processing_class=tokenizer)
    trainer.train()
    trainer.save_model(out / "final")
    tokenizer.save_pretrained(out / "final")
    print(f"saved final model to {out / 'final'}")


if __name__ == "__main__":
    main()
