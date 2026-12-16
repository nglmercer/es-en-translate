#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

import torch
from transformers import AutoTokenizer, MarianMTModel


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--decoder-layers", type=int, default=4)
    parser.add_argument("--encoder-layers", type=int, default=None)
    parser.add_argument("--no-preserve-final", action="store_true")
    parser.add_argument("--decoder-layer-ids", default=None, help="comma-separated zero-based decoder layers to keep")
    args = parser.parse_args()

    model = MarianMTModel.from_pretrained(args.model)
    original_layers = len(model.model.decoder.layers)
    keep_ids = None
    if args.decoder_layers > original_layers:
        raise ValueError("decoder-layers cannot exceed the source model")
    layers = list(model.model.decoder.layers)
    if args.decoder_layer_ids:
        keep_ids = [int(x) for x in args.decoder_layer_ids.split(",") if x.strip()]
        if len(set(keep_ids)) != len(keep_ids) or min(keep_ids) < 0 or max(keep_ids) >= original_layers:
            raise ValueError("decoder-layer-ids must be unique valid zero-based layer indices")
        keep = [layers[x] for x in keep_ids]
        args.decoder_layers = len(keep_ids)
    elif args.decoder_layers == original_layers:
        keep = layers
    elif args.no_preserve_final:
        keep = layers[: args.decoder_layers]
    else:
        keep = layers[: args.decoder_layers - 1] + [layers[-1]]
    model.model.decoder.layers = torch.nn.ModuleList(keep)
    model.config.decoder_layers = args.decoder_layers
    if hasattr(model.config, "num_hidden_layers"):
        model.config.num_hidden_layers = args.decoder_layers

    original_encoder_layers = len(model.model.encoder.layers)
    if args.encoder_layers is not None:
        if args.encoder_layers > original_encoder_layers:
            raise ValueError("encoder-layers cannot exceed the source model")
        encoder_layers = list(model.model.encoder.layers)
        if args.encoder_layers == original_encoder_layers:
            encoder_keep = encoder_layers
        elif args.no_preserve_final:
            encoder_keep = encoder_layers[: args.encoder_layers]
        else:
            encoder_keep = encoder_layers[: args.encoder_layers - 1] + [encoder_layers[-1]]
        model.model.encoder.layers = torch.nn.ModuleList(encoder_keep)
        model.config.encoder_layers = args.encoder_layers

    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(out)
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    tokenizer.save_pretrained(out)
    metadata = {
        "source_model": args.model,
        "original_decoder_layers": original_layers,
        "decoder_layers": args.decoder_layers,
        "decoder_layer_ids": keep_ids if args.decoder_layer_ids else None,
        "original_encoder_layers": original_encoder_layers,
        "encoder_layers": args.encoder_layers or original_encoder_layers,
        "parameters": sum(p.numel() for p in model.parameters()),
    }
    (out / "prune_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
