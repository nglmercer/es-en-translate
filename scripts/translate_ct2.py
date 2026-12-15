#!/usr/bin/env python3
import argparse

import ctranslate2
from transformers import PreTrainedTokenizerFast


def encode_source(tokenizer, text, direction, max_len):
    tag = "<to_es>" if direction == "en-es" else "<to_en>"
    ids = tokenizer(f"{tag} {text}", add_special_tokens=False)["input_ids"][: max_len - 1]
    ids.append(tokenizer.eos_token_id)
    return tokenizer.convert_ids_to_tokens(ids)


def decode_tokens(tokenizer, tokens):
    ids = []
    for token in tokens:
        token_id = tokenizer.convert_tokens_to_ids(token)
        if token_id is not None and token_id >= 0:
            ids.append(token_id)
    return tokenizer.decode(ids, skip_special_tokens=True).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--tokenizer", default=None)
    parser.add_argument("--direction", choices=["en-es", "es-en"], required=True)
    parser.add_argument("--text", required=True)
    parser.add_argument("--device", default="cpu")
    parser.add_argument("--beam-size", type=int, default=4)
    parser.add_argument("--max-len", type=int, default=128)
    parser.add_argument("--max-decoding-length", type=int, default=128)
    parser.add_argument("--inter-threads", type=int, default=1)
    parser.add_argument("--intra-threads", type=int, default=4)
    args = parser.parse_args()

    tokenizer_path = args.tokenizer or args.model
    tokenizer = PreTrainedTokenizerFast.from_pretrained(tokenizer_path)
    translator = ctranslate2.Translator(
        args.model,
        device=args.device,
        inter_threads=args.inter_threads,
        intra_threads=args.intra_threads,
    )
    source = encode_source(tokenizer, args.text, args.direction, args.max_len)
    result = translator.translate_batch(
        [source],
        target_prefix=[[tokenizer.pad_token]],
        beam_size=args.beam_size,
        max_decoding_length=args.max_decoding_length,
        no_repeat_ngram_size=3,
    )[0]
    print(decode_tokens(tokenizer, result.hypotheses[0]))


if __name__ == "__main__":
    main()
