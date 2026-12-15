#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

import torch
from transformers import GenerationConfig, MarianMTModel



def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--tokenizer-json", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--vocab-size", type=int, default=32001)
    args = parser.parse_args()

    vocab_size = args.vocab_size
    kept_pieces = vocab_size - 3
    to_en_id = kept_pieces
    to_es_id = kept_pieces + 1
    pad_id = kept_pieces + 2

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)

    model = MarianMTModel.from_pretrained(args.model)
    old_weight = model.get_input_embeddings().weight.detach().clone()
    old_logits_bias = model.final_logits_bias.detach().clone()
    old_pad_id = model.config.pad_token_id
    model.resize_token_embeddings(vocab_size)
    new_weight = model.get_input_embeddings().weight.detach()
    new_logits_bias = model.final_logits_bias.detach()

    vocab = json.load(open(Path(args.model) / "vocab.json", encoding="utf-8"))
    en_piece = vocab.get("▁English", 5)
    es_piece = vocab.get("▁Spanish", 6)
    with torch.no_grad():
        new_weight[:kept_pieces] = old_weight[:kept_pieces]
        new_weight[to_en_id] = old_weight[en_piece]
        new_weight[to_es_id] = old_weight[es_piece]
        new_weight[pad_id] = old_weight[old_pad_id]
        new_logits_bias[0, to_en_id] = old_logits_bias[0, en_piece]
        new_logits_bias[0, to_es_id] = old_logits_bias[0, es_piece]
        new_logits_bias[0, pad_id] = old_logits_bias[0, old_pad_id]

    model.config.vocab_size = vocab_size
    model.config.decoder_vocab_size = vocab_size
    model.config.pad_token_id = pad_id
    model.config.decoder_start_token_id = pad_id
    model.config.eos_token_id = 0
    model.config.bos_token_id = 0
    model.generation_config = GenerationConfig(
        decoder_start_token_id=pad_id,
        eos_token_id=0,
        forced_eos_token_id=0,
        pad_token_id=pad_id,
        bos_token_id=0,
        bad_words_ids=[[pad_id]],
        max_length=512,
        num_beams=2,
        renormalize_logits=True,
    )
    model.save_pretrained(out)

    source_tokenizer = json.load(open(args.tokenizer_json, encoding="utf-8"))
    pieces = source_tokenizer["model"]["vocab"][:kept_pieces]
    pieces += [["<to_en>", 0.0], ["<to_es>", 0.0], ["<pad>", 0.0]]
    source_tokenizer["model"]["vocab"] = pieces
    source_tokenizer["model"]["unk_id"] = 1
    source_tokenizer["normalizer"] = None
    specials = ["</s>", "<unk>", "<to_en>", "<to_es>", "<pad>"]
    ids = [0, 1, to_en_id, to_es_id, pad_id]
    source_tokenizer["added_tokens"] = [
        {
            "id": token_id,
            "special": True,
            "content": token,
            "single_word": False,
            "lstrip": False,
            "rstrip": False,
            "normalized": False,
        }
        for token, token_id in zip(specials, ids)
    ]
    with open(out / "tokenizer.json", "w", encoding="utf-8") as f:
        json.dump(source_tokenizer, f, ensure_ascii=False)

    tokenizer_config = {
        "eos_token": "</s>",
        "unk_token": "<unk>",
        "pad_token": "<pad>",
        "additional_special_tokens": ["<to_en>", "<to_es>"],
        "model_max_length": 512,
        "tokenizer_class": "PreTrainedTokenizerFast",
    }
    (out / "tokenizer_config.json").write_text(json.dumps(tokenizer_config, indent=2), encoding="utf-8")
    special_tokens = {
        "eos_token": "</s>",
        "unk_token": "<unk>",
        "pad_token": "<pad>",
        "additional_special_tokens": ["<to_en>", "<to_es>"],
    }
    (out / "special_tokens_map.json").write_text(json.dumps(special_tokens, indent=2), encoding="utf-8")
    metadata = {
        "source_model": args.model,
        "kept_pieces": kept_pieces,
        "vocab_size": vocab_size,
        "to_en_id": to_en_id,
        "to_es_id": to_es_id,
        "pad_id": pad_id,
        "parameters": sum(p.numel() for p in model.parameters()),
    }
    (out / "web_vocab_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
