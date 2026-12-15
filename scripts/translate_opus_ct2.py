#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

import ctranslate2
import sentencepiece as spm
from transformers import AutoTokenizer


def load_tokenizer(args):
    model_dir = Path(args.model)
    source_spm = model_dir / "source.spm"
    target_spm = model_dir / "target.spm"
    if source_spm.exists() and target_spm.exists():
        return (
            spm.SentencePieceProcessor(model_file=str(source_spm)),
            spm.SentencePieceProcessor(model_file=str(target_spm)),
            "spm",
        )
    tokenizer = AutoTokenizer.from_pretrained(args.tokenizer)
    return tokenizer, tokenizer, "hf"


def encode(tokenizer, kind, text, target_prefix, append_eos):
    if kind == "spm":
        pieces = tokenizer.encode(text, out_type=str)
        tokens = ([target_prefix] if target_prefix else []) + pieces
        if append_eos:
            tokens.append("</s>")
        return tokens
    full_text = text if target_prefix is None else f"{target_prefix} {text}"
    ids = tokenizer(full_text, truncation=True, max_length=512).input_ids
    return tokenizer.convert_ids_to_tokens(ids)


def decode(tokenizer, kind, tokens):
    tokens = [token for token in tokens if token not in {"</s>", "<s>", "<pad>"}]
    if kind == "spm":
        return tokenizer.decode(tokens).strip()
    ids = tokenizer.convert_tokens_to_ids(tokens)
    return tokenizer.decode(ids, skip_special_tokens=True).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--tokenizer", default=None, help="HF tokenizer fallback when source.spm/target.spm are absent")
    parser.add_argument("--text", required=True)
    parser.add_argument("--target-prefix", default=None, help="Optional OPUS target-language token such as >>spa<<")
    parser.add_argument("--beam-size", type=int, default=4)
    parser.add_argument("--max-decoding-length", type=int, default=128)
    parser.add_argument("--inter-threads", type=int, default=1)
    parser.add_argument("--intra-threads", type=int, default=4)
    args = parser.parse_args()

    source_tokenizer, target_tokenizer, kind = load_tokenizer(args)
    translator = ctranslate2.Translator(
        args.model,
        device="cpu",
        inter_threads=args.inter_threads,
        intra_threads=args.intra_threads,
    )
    config_path = Path(args.model) / "config.json"
    auto_eos = False
    if config_path.exists():
        auto_eos = bool(json.loads(config_path.read_text(encoding="utf-8")).get("add_source_eos"))
    source = encode(source_tokenizer, kind, args.text, args.target_prefix, not auto_eos)
    if kind == "hf" and auto_eos and source and source[-1] == "</s>":
        source = source[:-1]
    result = translator.translate_batch(
        [source],
        beam_size=args.beam_size,
        max_decoding_length=args.max_decoding_length,
        no_repeat_ngram_size=3,
    )[0]
    print(decode(target_tokenizer, kind, result.hypotheses[0]))


if __name__ == "__main__":
    main()
