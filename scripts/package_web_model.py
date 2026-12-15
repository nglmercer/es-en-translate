#!/usr/bin/env python3
import argparse
import hashlib
import json
import shutil
from pathlib import Path

CONFIG_FILES = [
    "config.json",
    "generation_config.json",
    "tokenizer.json",
    "tokenizer_config.json",
    "special_tokens_map.json",
]


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--export", required=True, help="Transformers.js export directory with config/tokenizer files")
    parser.add_argument("--q8-dir", required=True)
    parser.add_argument("--q4-dir", default=None)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    export = Path(args.export)
    q8 = Path(args.q8_dir)
    out = Path(args.output)
    if out.exists():
        shutil.rmtree(out)
    (out / "onnx").mkdir(parents=True)

    for name in CONFIG_FILES:
        source = export / name
        if source.exists():
            shutil.copy2(source, out / name)

    files = {
        "encoder_model_quantized.onnx": q8 / "encoder_model_quantized.onnx",
        "decoder_model_merged_quantized.onnx": q8 / "decoder_model_merged_quantized.onnx",
    }
    if args.q4_dir:
        q4 = Path(args.q4_dir)
        files.update({
            "encoder_model_q4f16.onnx": q4 / "encoder_model_q4f16.onnx",
            "decoder_model_merged_q4f16.onnx": q4 / "decoder_model_merged_q4f16.onnx",
        })

    metadata = {"files": {}}
    for target_name, source in files.items():
        if not source.exists():
            raise FileNotFoundError(source)
        target = out / "onnx" / target_name
        shutil.copy2(source, target)
        metadata["files"][target_name] = {
            "bytes": target.stat().st_size,
            "sha256": sha256(target),
        }

    metadata["total_bytes"] = sum(x["bytes"] for x in metadata["files"].values())
    (out / "web-model.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(out), "total_mb": round(metadata["total_bytes"] / 1e6, 1)}, indent=2))


if __name__ == "__main__":
    main()
