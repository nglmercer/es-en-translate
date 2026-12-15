#!/usr/bin/env python3
import argparse
import json
import time
from pathlib import Path

import ctranslate2
import sacrebleu
from datasets import load_dataset
from transformers import AutoTokenizer


def uses_auto_eos(model_path):
    config_path = Path(model_path) / "config.json"
    if not config_path.exists():
        return False
    return bool(json.loads(config_path.read_text(encoding="utf-8")).get("add_source_eos"))


def batched(items, size):
    for i in range(0, len(items), size):
        yield items[i : i + size]


def decode_tokens(tokenizer, tokens):
    tokens = [token for token in tokens if token not in {"</s>", "<pad>"}]
    ids = tokenizer.convert_tokens_to_ids(tokens)
    return tokenizer.decode(ids, skip_special_tokens=True).strip()


def evaluate_direction(translator, tokenizer, rows, direction, batch_size, beam_size, max_len, source_prefix=None, auto_eos=False):
    source_key = "en" if direction == "en-es" else "es"
    target_key = "es" if direction == "en-es" else "en"
    refs = [row[target_key] for row in rows]
    hyps = []
    start = time.time()
    for batch_rows in batched(rows, batch_size):
        sources = []
        for row in batch_rows:
            text = row[source_key] if source_prefix is None else f"{source_prefix} {row[source_key]}"
            ids = tokenizer(text, truncation=True, max_length=max_len).input_ids
            if auto_eos and ids and ids[-1] == tokenizer.eos_token_id:
                ids = ids[:-1]
            sources.append(tokenizer.convert_ids_to_tokens(ids))
        results = translator.translate_batch(
            sources,
            beam_size=beam_size,
            max_decoding_length=max_len,
            no_repeat_ngram_size=3,
        )
        hyps.extend(decode_tokens(tokenizer, result.hypotheses[0]) for result in results)
    elapsed = time.time() - start
    bleu = sacrebleu.corpus_bleu(hyps, [refs])
    chrf = sacrebleu.corpus_chrf(hyps, [refs])
    samples = [
        {"direction": direction, "source": row[source_key], "hypothesis": hyp, "reference": ref}
        for row, hyp, ref in zip(rows, hyps, refs)
    ]
    return {
        "bleu": round(bleu.score, 2),
        "chrf++": round(chrf.score, 2),
        "n": len(rows),
        "seconds": round(elapsed, 2),
        "sentences_per_second": round(len(rows) / max(elapsed, 1e-9), 2),
    }, samples


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--en-es-model", required=True)
    parser.add_argument("--es-en-model", required=True)
    parser.add_argument("--en-es-tokenizer", required=True)
    parser.add_argument("--es-en-tokenizer", required=True)
    parser.add_argument("--en-es-prefix", default=None)
    parser.add_argument("--es-en-prefix", default=None)
    parser.add_argument("--test-file", default="data/test.jsonl")
    parser.add_argument("--out", required=True)
    parser.add_argument("--max-samples", type=int, default=100)
    parser.add_argument("--batch-size", type=int, default=32)
    parser.add_argument("--max-len", type=int, default=128)
    parser.add_argument("--beam-size", type=int, default=4)
    parser.add_argument("--inter-threads", type=int, default=1)
    parser.add_argument("--intra-threads", type=int, default=4)
    parser.add_argument("--device", default="cpu", choices=["cpu", "cuda"])
    args = parser.parse_args()

    ds = load_dataset("json", data_files=args.test_file, split="train")
    rows = list(ds.select(range(min(args.max_samples, len(ds)))))
    result = {}
    all_samples = []
    for direction, model_path, tokenizer_path, source_prefix in [
        ("en-es", args.en_es_model, args.en_es_tokenizer, args.en_es_prefix),
        ("es-en", args.es_en_model, args.es_en_tokenizer, args.es_en_prefix),
    ]:
        tokenizer = AutoTokenizer.from_pretrained(tokenizer_path)
        translator = ctranslate2.Translator(model_path, device=args.device, inter_threads=args.inter_threads, intra_threads=args.intra_threads)
        metrics, samples = evaluate_direction(
            translator,
            tokenizer,
            rows,
            direction,
            args.batch_size,
            args.beam_size,
            args.max_len,
            source_prefix=source_prefix,
            auto_eos=uses_auto_eos(model_path),
        )
        result[direction] = metrics
        all_samples.extend(samples)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    with (out.parent / "evaluation_samples.jsonl").open("w", encoding="utf-8") as f:
        for row in all_samples:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print(f"written {out}")


if __name__ == "__main__":
    main()
