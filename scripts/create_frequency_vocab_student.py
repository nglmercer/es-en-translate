#!/usr/bin/env python3
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

import torch
from transformers import GenerationConfig, MarianMTModel, PreTrainedTokenizerFast


def iter_parallel_rows(paths):
    for path in paths:
        with open(path, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    yield json.loads(line)


def count_tokens(tokenizer, paths, batch_size=512, max_rows=None):
    counts_by_language = {"en": Counter(), "es": Counter()}
    totals = {"en": 0, "es": 0}
    rows = 0
    batch = []

    def flush():
        if not batch:
            return
        encoded = tokenizer(batch, add_special_tokens=False)["input_ids"]
        for language, ids in zip(batch_languages, encoded):
            counts_by_language[language].update(ids)
            totals[language] += len(ids)
        batch.clear()
        batch_languages.clear()

    batch_languages = []
    for row in iter_parallel_rows(paths):
        if "en" not in row or "es" not in row:
            continue
        batch.extend([row["en"], row["es"]])
        batch_languages.extend(["en", "es"])
        rows += 1
        if max_rows is not None and rows >= max_rows:
            break
        if len(batch) >= batch_size:
            flush()
    flush()
    return counts_by_language, totals, rows


def prune_layers(model, encoder_layers=None, decoder_layers=None):
    if decoder_layers is not None:
        original = list(model.model.decoder.layers)
        if decoder_layers > len(original):
            raise ValueError("decoder-layers cannot exceed the source model")
        keep = original if decoder_layers == len(original) else original[: decoder_layers - 1] + [original[-1]]
        model.model.decoder.layers = torch.nn.ModuleList(keep)
        model.config.decoder_layers = decoder_layers
        if hasattr(model.config, "num_hidden_layers"):
            model.config.num_hidden_layers = decoder_layers

    if encoder_layers is not None:
        original = list(model.model.encoder.layers)
        if encoder_layers > len(original):
            raise ValueError("encoder-layers cannot exceed the source model")
        keep = original if encoder_layers == len(original) else original[: encoder_layers - 1] + [original[-1]]
        model.model.encoder.layers = torch.nn.ModuleList(keep)
        model.config.encoder_layers = encoder_layers


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--tokenizer-json", required=True)
    parser.add_argument("--frequency-file", action="append", required=True)
    parser.add_argument("--direction", choices=["en-es", "es-en"], required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--vocab-size", type=int, default=32001)
    parser.add_argument("--encoder-layers", type=int, default=None)
    parser.add_argument("--decoder-layers", type=int, default=None)
    parser.add_argument("--max-rows", type=int, default=None)
    parser.add_argument("--counts-cache", default=None, help="Optional JSON cache for frequency counts; reused only when inputs match")
    parser.add_argument("--source-weight", type=float, default=1.0, help="Weight of source-language token frequency during vocabulary selection")
    args = parser.parse_args()

    vocab_size = args.vocab_size
    kept_pieces = vocab_size - 3
    to_en_id = kept_pieces
    to_es_id = kept_pieces + 1
    pad_id = kept_pieces + 2

    source_tokenizer = json.load(open(args.tokenizer_json, encoding="utf-8"))
    old_entries = source_tokenizer["model"]["vocab"]
    if kept_pieces > len(old_entries):
        raise ValueError("vocab-size exceeds source tokenizer")

    fast_tokenizer = PreTrainedTokenizerFast(tokenizer_file=args.tokenizer_json)
    cache_key = {
        "version": 2,
        "tokenizer_sha256": hashlib.sha256(Path(args.tokenizer_json).read_bytes()).hexdigest(),
        "frequency_files": [
            {"path": str(Path(x).resolve()), "bytes": Path(x).stat().st_size, "mtime_ns": Path(x).stat().st_mtime_ns}
            for x in args.frequency_file
        ],
        "max_rows": args.max_rows,
    }
    counts_by_language = totals = rows = None
    if args.counts_cache and Path(args.counts_cache).exists():
        cached = json.loads(Path(args.counts_cache).read_text(encoding="utf-8"))
        if cached.get("key") == cache_key:
            counts_by_language = {
                language: Counter({int(k): v for k, v in values.items()})
                for language, values in cached["counts_by_language"].items()
            }
            totals = cached["totals"]
            rows = cached["rows"]
    if counts_by_language is None:
        counts_by_language, totals, rows = count_tokens(
            fast_tokenizer,
            args.frequency_file,
            max_rows=args.max_rows,
        )
        if args.counts_cache:
            cache_path = Path(args.counts_cache)
            cache_path.parent.mkdir(parents=True, exist_ok=True)
            cache_path.write_text(json.dumps({
                "key": cache_key,
                "counts_by_language": {
                    language: {str(k): v for k, v in values.items()}
                    for language, values in counts_by_language.items()
                },
                "totals": totals,
                "rows": rows,
            }), encoding="utf-8")

    source_language, target_language = ("en", "es") if args.direction == "en-es" else ("es", "en")
    counts = Counter()
    for token_id, count in counts_by_language[source_language].items():
        counts[token_id] += count * args.source_weight
    for token_id, count in counts_by_language[target_language].items():
        counts[token_id] += count
    total_tokens = totals[source_language] * args.source_weight + totals[target_language]


    ranked = sorted(
        ((token_id, count) for token_id, count in counts.items() if 2 <= token_id < len(old_entries)),
        key=lambda item: (-item[1], item[0]),
    )
    selected_middle = [token_id for token_id, _ in ranked[: kept_pieces - 2]]
    selected_ids = [0, 1] + selected_middle
    if len(selected_ids) != kept_pieces:
        raise ValueError(f"not enough tokenizer pieces: selected {len(selected_ids)}, need {kept_pieces}")

    selected_set = set(selected_ids)
    naive_ids = set(range(kept_pieces))
    frequency_coverage = sum(count for token_id, count in counts.items() if token_id in selected_set) / max(total_tokens, 1)
    naive_coverage = sum(count for token_id, count in counts.items() if token_id in naive_ids) / max(total_tokens, 1)
    coverage_by_language = {
        language: sum(count for token_id, count in counts_by_language[language].items() if token_id in selected_set) / max(totals[language], 1)
        for language in ("en", "es")
    }
    naive_coverage_by_language = {
        language: sum(count for token_id, count in counts_by_language[language].items() if token_id in naive_ids) / max(totals[language], 1)
        for language in ("en", "es")
    }

    model = MarianMTModel.from_pretrained(args.model)
    old_weight = model.get_input_embeddings().weight.detach().clone()
    old_logits_bias = model.final_logits_bias.detach().clone()
    old_pad_id = model.config.pad_token_id
    model.resize_token_embeddings(vocab_size)
    new_weight = model.get_input_embeddings().weight.detach()
    new_logits_bias = model.final_logits_bias.detach()

    vocab = json.load(open(Path(args.model) / "vocab.json", encoding="utf-8"))
    en_piece = vocab["▁English"]
    es_piece = vocab["▁Spanish"]
    with torch.no_grad():
        for new_id, old_id in enumerate(selected_ids):
            new_weight[new_id] = old_weight[old_id]
            new_logits_bias[0, new_id] = old_logits_bias[0, old_id]
        new_weight[to_en_id] = old_weight[en_piece]
        new_weight[to_es_id] = old_weight[es_piece]
        new_weight[pad_id] = old_weight[old_pad_id]
        new_logits_bias[0, to_en_id] = old_logits_bias[0, en_piece]
        new_logits_bias[0, to_es_id] = old_logits_bias[0, es_piece]
        new_logits_bias[0, pad_id] = old_logits_bias[0, old_pad_id]

    prune_layers(model, args.encoder_layers, args.decoder_layers)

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

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(out)

    pieces = [old_entries[token_id] for token_id in selected_ids]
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

    vocab_map = {
        "selected_ids": selected_ids,
        "special_ids": {"to_en": to_en_id, "to_es": to_es_id, "pad": pad_id},
        "special_source_ids": {"to_en": en_piece, "to_es": es_piece, "pad": old_pad_id},
    }
    (out / "vocab-map.json").write_text(json.dumps(vocab_map), encoding="utf-8")

    metadata = {
        "source_model": args.model,
        "direction": args.direction,
        "frequency_files": args.frequency_file,
        "frequency_rows": rows,
        "frequency_tokens": total_tokens,
        "kept_pieces": kept_pieces,
        "vocab_size": vocab_size,
        "source_weight": args.source_weight,
        "frequency_coverage": frequency_coverage,
        "naive_prefix_coverage": naive_coverage,
        "coverage_by_language": coverage_by_language,
        "naive_prefix_coverage_by_language": naive_coverage_by_language,
        "token_totals_by_language": totals,
        "coverage_gain": frequency_coverage - naive_coverage,
        "to_en_id": to_en_id,
        "to_es_id": to_es_id,
        "pad_id": pad_id,
        "encoder_layers": model.config.encoder_layers,
        "decoder_layers": model.config.decoder_layers,
        "parameters": sum(p.numel() for p in model.parameters()),
        "top_selected": [
            {"new_id": new_id, "old_id": old_id, "piece": old_entries[old_id][0], "count": counts[old_id]}
            for new_id, old_id in enumerate(selected_ids[:32])
        ],
    }
    (out / "web_vocab_metadata.json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(metadata, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
