#!/usr/bin/env python3
"""Clean end-to-end build for the web-target 48k directional models.

Run with the conversion environment from requirements-web-convert.txt. The build
starts from the original directional Hugging Face checkpoints and recreates the
reduced-vocabulary students, ONNX exports, q8 artifacts, gzip files and manifest.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

from transformers import AutoTokenizer

_REPO_ROOT = Path(__file__).resolve().parents[1]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from scripts.transformersjs.extra.marian import generate_tokenizer_json


MODEL_FILES = [
    "model.safetensors",
    "config.json",
    "generation_config.json",
    "tokenizer_config.json",
    "special_tokens_map.json",
    "vocab.json",
    "source.spm",
    "target.spm",
]


def resolve_model_path(value, work):
    path = Path(value)
    if path.exists():
        return path.resolve()
    from huggingface_hub import snapshot_download

    return Path(snapshot_download(
        value,
        cache_dir=work / "hf-cache",
        allow_patterns=MODEL_FILES,
    )).resolve()


DIRECTIONS = {
    "en-es": {"source_key": "en", "test_text": "Hello world. How are you?"},
    "es-en": {"source_key": "es", "test_text": "Hola mundo. ¿Cómo estás?"},
}


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(command, cwd, log_file):
    started = time.time()
    with open(log_file, "w", encoding="utf-8") as log:
        subprocess.run(command, cwd=cwd, check=True, stdout=log, stderr=subprocess.STDOUT)
    return round(time.time() - started, 1)


def write_full_tokenizer(model_path, output):
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    tokenizer_json = generate_tokenizer_json(model_path, tokenizer)
    # The original Marian SentencePiece precompiled normalizer cannot be represented
    # faithfully in tokenizer.json. The students were validated with this exact fast
    # tokenizer configuration, so keep it explicit and deterministic.
    tokenizer_json["normalizer"] = None
    tokenizer_json["model"]["unk_id"] = 1
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(tokenizer_json, separators=(",", ":")), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--en-es-model", required=True)
    parser.add_argument("--es-en-model", required=True)
    parser.add_argument("--work-dir", required=True)
    parser.add_argument("--vocab-size", type=int, default=48001)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--gzip-only-artifacts", action="store_true", help="Omit uncompressed ONNX files after verifying the gzip copies")
    parser.add_argument("--python", default=sys.executable, help="Python with the conversion dependencies")
    args = parser.parse_args()

    repo = Path(__file__).resolve().parents[1]
    work = Path(args.work_dir).resolve()
    if work.exists():
        if not args.overwrite:
            raise SystemExit(f"{work} exists; pass --overwrite for a clean rebuild")
        shutil.rmtree(work)
    work.mkdir(parents=True)

    models = {
        "en-es": resolve_model_path(args.en_es_model, work),
        "es-en": resolve_model_path(args.es_en_model, work),
    }
    manifest = {
        "vocab_size": args.vocab_size,
        "inputs": {},
        "steps": {},
        "outputs": {},
    }

    for direction, model_path in models.items():
        name = f"webtiny{str(args.vocab_size)[:2]}k-{direction}"
        input_weight = model_path / "model.safetensors"
        manifest["inputs"][direction] = {
            "model": str(model_path),
            "weight_sha256": sha256(input_weight) if input_weight.exists() else None,
        }

        tokenizer_path = work / "tokenizers" / f"{name}.full-tokenizer.json"
        write_full_tokenizer(model_path, tokenizer_path)

        student = work / "students" / name
        manifest["steps"][f"{direction}-student-seconds"] = run([
            args.python, str(repo / "scripts/create_web_vocab_student.py"),
            "--model", str(model_path),
            "--tokenizer-json", str(tokenizer_path),
            "--output", str(student),
            "--vocab-size", str(args.vocab_size),
        ], repo, work / f"{name}-student.log")

        exports = work / "exports"
        manifest["steps"][f"{direction}-convert-seconds"] = run([
            args.python, "-m", "scripts.transformersjs.convert",
            "--model_id", str(student),
            "--task", "text2text-generation-with-past",
            "--output_parent_dir", str(exports),
            "--skip_validation", "true",
        ], repo, work / f"{name}-convert.log")
        export = exports / name

        quant_input = work / "quant-input" / name
        quant_input.mkdir(parents=True)
        for filename in ["encoder_model.onnx", "decoder_model_merged.onnx"]:
            os.symlink((export / "onnx" / filename).resolve(), quant_input / filename)

        q8 = work / "q8" / name
        manifest["steps"][f"{direction}-q8-seconds"] = run([
            args.python, "-m", "scripts.transformersjs.quantize",
            "--input_folder", str(quant_input),
            "--output_folder", str(q8),
            "--modes", "q8",
            "--per_channel", "true",
            "--reduce_range", "true",
        ], repo, work / f"{name}-q8.log")

        release = work / "release" / f"{name}-q8"
        manifest["steps"][f"{direction}-package-seconds"] = run([
            sys.executable, str(repo / "scripts/package_web_model.py"),
            "--export", str(export),
            "--q8-dir", str(q8),
            "--output", str(release),
            "--gzip",
        ] + (["--gzip-only"] if args.gzip_only_artifacts else []), repo, work / f"{name}-package.log")

        metadata = json.loads((release / "web-model.json").read_text())
        manifest["outputs"][direction] = {
            "release": str(release),
            "uncompressed_bytes": metadata["total_bytes"],
            "gzip_bytes": metadata["gzip_total_bytes"],
            "compression_ratio": round(metadata["total_bytes"] / metadata["gzip_total_bytes"], 3),
            "files": metadata["files"],
        }

    (work / "release" / "build-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(json.dumps({k: {x: y[x] for x in ["uncompressed_bytes", "gzip_bytes", "compression_ratio"]} for k, y in manifest["outputs"].items()}, indent=2))


if __name__ == "__main__":
    main()
