#!/usr/bin/env python3
import argparse
from pathlib import Path

from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers
from transformers import PreTrainedTokenizerFast

SPECIALS = ["</s>", "<s>", "<unk>", "<to_en>", "<to_es>", "<pad>"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--corpus", default="data/tokenizer_corpus.txt")
    parser.add_argument("--out", default="tokenizer")
    parser.add_argument("--vocab-size", type=int, default=32000)
    args = parser.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    tok = Tokenizer(models.BPE(unk_token="<unk>"))
    tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=True)
    tok.decoder = decoders.ByteLevel()
    trainer = trainers.BpeTrainer(
        vocab_size=args.vocab_size,
        min_frequency=2,
        special_tokens=SPECIALS,
        show_progress=True,
    )
    tok.train([args.corpus], trainer)

    fast = PreTrainedTokenizerFast(
        tokenizer_object=tok,
        unk_token="<unk>",
        bos_token="<s>",
        eos_token="</s>",
        pad_token="<pad>",
        additional_special_tokens=["<to_en>", "<to_es>"],
    )
    fast.save_pretrained(out)

    ids = {token: fast.convert_tokens_to_ids(token) for token in SPECIALS}
    print(f"saved={out} vocab={len(fast)} special_ids={ids}")


if __name__ == "__main__":
    main()
