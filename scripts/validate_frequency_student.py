#!/usr/bin/env python3
import argparse
import json
from pathlib import Path

import torch
from transformers import MarianMTModel, PreTrainedTokenizerFast


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-model", required=True)
    parser.add_argument("--student", required=True)
    parser.add_argument("--text", default="Hello world. How are you?")
    args = parser.parse_args()

    student = Path(args.student)
    vocab_map = json.loads((student / "vocab-map.json").read_text(encoding="utf-8"))
    source = MarianMTModel.from_pretrained(args.source_model)
    model = MarianMTModel.from_pretrained(student)
    source_weight = source.get_input_embeddings().weight.detach()
    student_weight = model.get_input_embeddings().weight.detach()
    source_bias = source.final_logits_bias.detach()
    student_bias = model.final_logits_bias.detach()

    mismatches = []
    with torch.no_grad():
        for new_id, old_id in enumerate(vocab_map["selected_ids"]):
            if not torch.equal(student_weight[new_id], source_weight[old_id]):
                mismatches.append(("embedding", new_id, old_id))
            if not torch.equal(student_bias[0, new_id], source_bias[0, old_id]):
                mismatches.append(("logits_bias", new_id, old_id))
        for name, new_id in vocab_map["special_ids"].items():
            old_id = vocab_map["special_source_ids"][name]
            if not torch.equal(student_weight[new_id], source_weight[old_id]):
                mismatches.append(("special_embedding", new_id, old_id))
            if not torch.equal(student_bias[0, new_id], source_bias[0, old_id]):
                mismatches.append(("special_logits_bias", new_id, old_id))

    tokenizer = PreTrainedTokenizerFast.from_pretrained(student)
    encoded = tokenizer(args.text, add_special_tokens=False)["input_ids"]
    if not encoded or any(token_id >= model.config.vocab_size for token_id in encoded):
        raise RuntimeError(f"invalid tokenizer ids: {encoded}")

    result = {
        "embedding_rows_checked": len(vocab_map["selected_ids"]) + 3,
        "logits_bias_rows_checked": len(vocab_map["selected_ids"]) + 3,
        "mismatches": mismatches[:20],
        "encoded_length": len(encoded),
        "valid": not mismatches,
    }
    print(json.dumps(result, indent=2))
    if mismatches:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
