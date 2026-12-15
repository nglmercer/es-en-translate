#!/usr/bin/env python3
import argparse
import inspect
import json
import math
import os
import random
import time
from pathlib import Path

import numpy as np
import torch
from datasets import load_dataset
from transformers import (
    DataCollatorForSeq2Seq,
    MarianConfig,
    MarianMTModel,
    PreTrainedTokenizerFast,
    Trainer,
    TrainingArguments,
)

MODEL_SHAPES = {
    "tiny": {
        "d_model": 512,
        "encoder_layers": 6,
        "decoder_layers": 6,
        "encoder_ffn_dim": 2048,
        "decoder_ffn_dim": 2048,
        "encoder_attention_heads": 8,
        "decoder_attention_heads": 8,
    },
    "small": {
        "d_model": 768,
        "encoder_layers": 6,
        "decoder_layers": 6,
        "encoder_ffn_dim": 3072,
        "decoder_ffn_dim": 3072,
        "encoder_attention_heads": 12,
        "decoder_attention_heads": 12,
    },
    "base": {
        "d_model": 1024,
        "encoder_layers": 8,
        "decoder_layers": 8,
        "encoder_ffn_dim": 4096,
        "decoder_ffn_dim": 4096,
        "encoder_attention_heads": 16,
        "decoder_attention_heads": 16,
    },
}


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def count_parameters(model):
    return sum(p.numel() for p in model.parameters())


def load_parallel(path):
    return load_dataset("json", data_files=str(path), split="train")


def make_bidirectional(batch):
    input_text = []
    target_text = []
    for en, es in zip(batch["en"], batch["es"]):
        input_text.append(f"<to_es> {en}")
        target_text.append(es)
        input_text.append(f"<to_en> {es}")
        target_text.append(en)
    return {"input_text": input_text, "target_text": target_text}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--size", choices=sorted(MODEL_SHAPES), required=True)
    parser.add_argument("--encoder-layers", type=int, default=None)
    parser.add_argument("--decoder-layers", type=int, default=None)
    parser.add_argument("--tokenizer", default="tokenizer")
    parser.add_argument("--train-file", default="data/train.jsonl")
    parser.add_argument("--valid-file", default="data/validation.jsonl")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--max-pairs", type=int, default=None)
    parser.add_argument("--max-valid-pairs", type=int, default=1000)
    parser.add_argument("--max-len", type=int, default=160)
    parser.add_argument("--max-steps", type=int, default=20000)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--eval-batch-size", type=int, default=32)
    parser.add_argument("--grad-accum", type=int, default=2)
    parser.add_argument("--lr", type=float, default=5e-4)
    parser.add_argument("--warmup-steps", type=int, default=1000)
    parser.add_argument("--save-steps", type=int, default=1000)
    parser.add_argument("--eval-steps", type=int, default=1000)
    parser.add_argument("--logging-steps", type=int, default=50)
    parser.add_argument("--num-workers", type=int, default=4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--gradient-checkpointing", action="store_true")
    parser.add_argument("--init-model", default=None, help="Initialize weights from an existing HF model directory")
    parser.add_argument("--resume", action="store_true", help="Resume from the latest checkpoint in output-dir")
    args = parser.parse_args()

    set_seed(args.seed)
    out = Path(args.output_dir)
    out.mkdir(parents=True, exist_ok=True)

    tokenizer = PreTrainedTokenizerFast.from_pretrained(args.tokenizer)
    eos_id = tokenizer.eos_token_id
    pad_id = tokenizer.pad_token_id
    if eos_id is None or pad_id is None:
        raise ValueError("Tokenizer must define eos and pad tokens")

    raw_train = load_parallel(args.train_file)
    raw_valid = load_parallel(args.valid_file)
    if args.max_pairs:
        raw_train = raw_train.select(range(min(args.max_pairs, len(raw_train))))
    if args.max_valid_pairs:
        raw_valid = raw_valid.select(range(min(args.max_valid_pairs, len(raw_valid))))

    def prepare_directional(ds, desc):
        if "input_text" in ds.column_names and "target_text" in ds.column_names:
            keep = [c for c in ds.column_names if c not in {"input_text", "target_text"}]
            if keep:
                ds = ds.remove_columns(keep)
            return ds
        return ds.map(
            make_bidirectional,
            batched=True,
            batch_size=1000,
            remove_columns=ds.column_names,
            num_proc=args.num_workers,
            desc=desc,
        )

    train_bi = prepare_directional(raw_train, "expanding train directions")
    valid_bi = prepare_directional(raw_valid, "expanding validation directions")

    def tokenize(batch):
        input_ids = []
        labels = []
        lengths = []
        for source, target in zip(batch["input_text"], batch["target_text"]):
            src = tokenizer(source, add_special_tokens=False)["input_ids"][: args.max_len - 1] + [eos_id]
            tgt = tokenizer(target, add_special_tokens=False)["input_ids"][: args.max_len - 1] + [eos_id]
            input_ids.append(src)
            labels.append(tgt)
            lengths.append(len(src))
        return {"input_ids": input_ids, "labels": labels, "length": lengths}

    train_tok = train_bi.map(
        tokenize,
        batched=True,
        batch_size=1000,
        remove_columns=train_bi.column_names,
        num_proc=args.num_workers,
        desc="tokenizing train",
    )
    valid_tok = valid_bi.map(
        tokenize,
        batched=True,
        batch_size=1000,
        remove_columns=valid_bi.column_names,
        num_proc=args.num_workers,
        desc="tokenizing validation",
    )

    shape = dict(MODEL_SHAPES[args.size])
    if args.encoder_layers is not None:
        shape["encoder_layers"] = args.encoder_layers
    if args.decoder_layers is not None:
        shape["decoder_layers"] = args.decoder_layers
    model_vocab_size = max(tokenizer.get_vocab().values()) + 1
    config_kwargs = {
        "vocab_size": model_vocab_size,
        "decoder_start_token_id": pad_id,
        "eos_token_id": eos_id,
        "pad_token_id": pad_id,
        "bos_token_id": tokenizer.bos_token_id,
        "max_position_embeddings": max(512, args.max_len),
        "dropout": 0.1,
        "attention_dropout": 0.1,
        "activation_dropout": 0.1,
        "init_std": 0.02,
        "scale_embedding": True,
        **shape,
    }
    accepted = set(inspect.signature(MarianConfig.__init__).parameters)
    config = MarianConfig(**{k: v for k, v in config_kwargs.items() if k in accepted})
    if args.init_model:
        model = MarianMTModel.from_pretrained(args.init_model, config=config)
    else:
        model = MarianMTModel(config)
    if args.gradient_checkpointing:
        model.gradient_checkpointing_enable()

    params = count_parameters(model)
    metadata = {
        "size": args.size,
        "shape": shape,
        "parameters": params,
        "vocab_size": model_vocab_size,
        "tokenizer_vocab_size": len(tokenizer),
        "train_examples": len(train_tok),
        "valid_examples": len(valid_tok),
        "max_len": args.max_len,
        "created_at": int(time.time()),
    }
    (out / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))

    collator = DataCollatorForSeq2Seq(tokenizer=tokenizer, model=model, padding=True, label_pad_token_id=-100)
    use_cuda = torch.cuda.is_available()
    train_args = TrainingArguments(
        output_dir=str(out),
        overwrite_output_dir=True,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.eval_batch_size,
        gradient_accumulation_steps=args.grad_accum,
        max_steps=args.max_steps,
        learning_rate=args.lr,
        lr_scheduler_type="inverse_sqrt",
        warmup_steps=args.warmup_steps,
        optim="adamw_torch",
        weight_decay=0.01,
        label_smoothing_factor=0.1,
        fp16=use_cuda,
        logging_steps=args.logging_steps,
        eval_strategy="steps",
        eval_steps=args.eval_steps,
        save_strategy="steps",
        save_steps=args.save_steps,
        save_total_limit=3,
        report_to=[],
        seed=args.seed,
        dataloader_num_workers=args.num_workers,
        gradient_checkpointing=args.gradient_checkpointing,
        group_by_length=True,
        length_column_name="length",
        remove_unused_columns=True,
    )

    trainer = Trainer(
        model=model,
        args=train_args,
        train_dataset=train_tok,
        eval_dataset=valid_tok,
        data_collator=collator,
    )
    trainer.train(resume_from_checkpoint=args.resume)
    trainer.save_model(out / "final")
    tokenizer.save_pretrained(out / "final")
    print(f"saved final model to {out / 'final'}")


if __name__ == "__main__":
    main()
