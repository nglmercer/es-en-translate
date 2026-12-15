#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

import ctranslate2
import sentencepiece as spm
from transformers import PreTrainedTokenizerFast


def load_ct2_config(model_dir):
    path = model_dir / "config.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


def translate_custom(model_dir, text, direction, beam_size, max_len, inter_threads, intra_threads, device):
    from transformers import AutoTokenizer

    tokenizer = PreTrainedTokenizerFast.from_pretrained(str(model_dir))
    tag = "<to_es>" if direction == "en-es" else "<to_en>"
    ids = tokenizer(f"{tag} {text}", add_special_tokens=False)["input_ids"][: max_len - 1]
    ids.append(tokenizer.eos_token_id)
    source = tokenizer.convert_ids_to_tokens(ids)
    translator = ctranslate2.Translator(str(model_dir), device=device, inter_threads=inter_threads, intra_threads=intra_threads)
    result = translator.translate_batch(
        [source],
        target_prefix=[[tokenizer.pad_token]],
        beam_size=beam_size,
        max_decoding_length=max_len,
        no_repeat_ngram_size=3,
    )[0]
    output_ids = []
    for token in result.hypotheses[0]:
        token_id = tokenizer.convert_tokens_to_ids(token)
        if token_id is not None and token_id >= 0:
            output_ids.append(token_id)
    return tokenizer.decode(output_ids, skip_special_tokens=True).strip()


def translate_opus(model_dir, text, target_prefix, beam_size, max_len, inter_threads, intra_threads, device):
    source_sp = spm.SentencePieceProcessor(model_file=str(model_dir / "source.spm"))
    target_sp = spm.SentencePieceProcessor(model_file=str(model_dir / "target.spm"))
    config = load_ct2_config(model_dir)
    source = source_sp.encode(text, out_type=str)
    if target_prefix:
        source.insert(0, target_prefix)
    if not config.get("add_source_eos"):
        source.append("</s>")
    translator = ctranslate2.Translator(str(model_dir), device=device, inter_threads=inter_threads, intra_threads=intra_threads)
    result = translator.translate_batch(
        [source],
        beam_size=beam_size,
        max_decoding_length=max_len,
        no_repeat_ngram_size=3,
    )[0]
    tokens = [token for token in result.hypotheses[0] if token not in {"</s>", "<s>", "<pad>"}]
    return target_sp.decode(tokens).strip()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--text", required=True)
    parser.add_argument("--direction", choices=["en-es", "es-en"], default="en-es", help="Only needed for tiny-bidirectional-int8")
    parser.add_argument("--target-prefix", default=None, help="Use >>spa<< for base-en-es-int8")
    parser.add_argument("--beam-size", type=int, default=2)
    parser.add_argument("--max-len", type=int, default=128)
    parser.add_argument("--inter-threads", type=int, default=1)
    parser.add_argument("--intra-threads", type=int, default=4)
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    args = parser.parse_args()

    model_dir = Path(args.model)
    target_prefix = args.target_prefix
    if target_prefix is None:
        if "base-en-es" in model_dir.name:
            target_prefix = ">>spa<<"
        elif "base-es-en" in model_dir.name:
            target_prefix = ">>eng<<"
    if (model_dir / "source.spm").exists():
        print(translate_opus(model_dir, args.text, target_prefix, args.beam_size, args.max_len, args.inter_threads, args.intra_threads, args.device))
    else:
        print(translate_custom(model_dir, args.text, args.direction, args.beam_size, args.max_len, args.inter_threads, args.intra_threads, args.device))


if __name__ == "__main__":
    main()
