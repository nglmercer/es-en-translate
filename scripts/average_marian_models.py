#!/usr/bin/env python3
"""Interpolate two same-architecture Marian checkpoints."""

import argparse
import shutil
from pathlib import Path

import torch
from safetensors.torch import load_file, save_file


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model-a", required=True, help="checkpoint kept with weight alpha")
    parser.add_argument("--model-b", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--alpha", type=float, default=0.5, help="weight for model-a")
    args = parser.parse_args()
    if not 0 <= args.alpha <= 1:
        raise ValueError("alpha must be in [0, 1]")

    a_dir = Path(args.model_a)
    b_dir = Path(args.model_b)
    out = Path(args.output)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    a = load_file(a_dir / "model.safetensors")
    b = load_file(b_dir / "model.safetensors")
    if set(a) != set(b):
        raise ValueError("state dict keys differ")
    merged = {}
    for key in a:
        if a[key].shape != b[key].shape:
            raise ValueError(f"shape differs for {key}")
        merged[key] = a[key].to(torch.float32) * args.alpha + b[key].to(torch.float32) * (1 - args.alpha)
    save_file(merged, out / "model.safetensors", metadata={"format": "pt"})

    for src in a_dir.iterdir():
        if src.is_file() and src.name not in {"model.safetensors", "training_args.bin"}:
            shutil.copy2(src, out / src.name)
    print(f"saved alpha={args.alpha} interpolation to {out}")


if __name__ == "__main__":
    main()
