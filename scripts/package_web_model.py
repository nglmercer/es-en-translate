#!/usr/bin/env python3
import argparse
import gzip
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


def sha256_gzip(path):
    digest = hashlib.sha256()
    with gzip.open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--export", required=True, help="Transformers.js export directory with config/tokenizer files")
    parser.add_argument("--q8-dir", required=True)
    parser.add_argument("--q4-dir", default=None)
    parser.add_argument("--output", required=True)
    parser.add_argument("--gzip", action="store_true", help="Also write deterministic gzip copies for browser-side decompression")
    parser.add_argument("--gzip-only", action="store_true", help="Remove uncompressed ONNX files after verifying the gzip copies")
    args = parser.parse_args()
    if args.gzip_only:
        args.gzip = True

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

    readme = f"""---
license: apache-2.0
tags:
  - translation
  - onnx
  - transformers.js
---

# {out.name}

Quantized ONNX browser artifact for Spanish-English translation with Transformers.js.

This repository is a web runtime artifact, not the original PyTorch checkpoint. The `.onnx.gz` files are lossless gzip copies intended to be decompressed transparently by the service worker in `nglmercer/es-en-translate`. ONNX byte hashes and verification results are recorded in `web-model.json`.

See https://github.com/nglmercer/es-en-translate/blob/main/docs/web-runtime.md for conversion, validation and integration details.
"""
    (out / "README.md").write_text(readme, encoding="utf-8")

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
        if args.gzip:
            compressed = target.with_name(target.name + ".gz")
            with open(target, "rb") as source_file, gzip.GzipFile(compressed, "wb", compresslevel=9, mtime=0) as target_file:
                shutil.copyfileobj(source_file, target_file, 1024 * 1024)
            decompressed_sha256 = sha256_gzip(compressed)
            metadata["files"][target_name + ".gz"] = {
                "bytes": compressed.stat().st_size,
                "sha256": sha256(compressed),
                "decompressed_sha256": decompressed_sha256,
                "lossless_verified": decompressed_sha256 == metadata["files"][target_name]["sha256"],
            }
            if not metadata["files"][target_name + ".gz"]["lossless_verified"]:
                raise RuntimeError(f"gzip verification failed for {compressed}")
            metadata["files"][target_name]["included"] = not args.gzip_only
            metadata["files"][target_name + ".gz"]["included"] = True
            if args.gzip_only:
                target.unlink()

    metadata["total_bytes"] = sum(x["bytes"] for name, x in metadata["files"].items() if not name.endswith(".gz"))
    metadata["gzip_total_bytes"] = sum(x["bytes"] for name, x in metadata["files"].items() if name.endswith(".gz"))
    (out / "web-model.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps({"output": str(out), "total_mb": round(metadata["total_bytes"] / 1e6, 1), "gzip_mb": round(metadata["gzip_total_bytes"] / 1e6, 1)}, indent=2))


if __name__ == "__main__":
    main()
