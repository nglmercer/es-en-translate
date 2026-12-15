#!/usr/bin/env python3
import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOKENIZER_FILES = ["tokenizer.json", "tokenizer_config.json", "special_tokens_map.json", "source.spm", "target.spm", "vocab.json"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True)
    parser.add_argument("--tokenizer", default="tokenizer")
    parser.add_argument("--output", required=True)
    parser.add_argument("--quantization", default="int8", choices=["int8", "int8_float32", "int8_float16", "int16", "float16", "float32"])
    args = parser.parse_args()

    model_dir = Path(args.model).resolve()
    tokenizer_dir = Path(args.tokenizer).resolve()
    output = Path(args.output)
    if output.exists():
        shutil.rmtree(output)
    output.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        staged = Path(tmp) / "model"
        staged.mkdir()
        for src in model_dir.iterdir():
            if src.is_file():
                (staged / src.name).symlink_to(src)
        for name in TOKENIZER_FILES:
            src = tokenizer_dir / name
            dst = staged / name
            if dst.exists() or dst.is_symlink():
                dst.unlink()
            if src.exists():
                shutil.copy2(src, dst)

        converter = Path(sys.executable).with_name("ct2-transformers-converter")
        cmd = [
            str(converter if converter.exists() else "ct2-transformers-converter"),
            "--model", str(staged),
            "--output_dir", str(output),
            "--quantization", args.quantization,
        ]
        subprocess.run(cmd, check=True)

    for name in TOKENIZER_FILES:
        src = tokenizer_dir / name
        if src.exists():
            shutil.copy2(src, output / name)
    print(f"exported {args.model} to {output}")


if __name__ == "__main__":
    main()
