# es-en-translate-distill

Training, evaluation and deployment files for the Spanish-English translation students trained in this project.

## Contents

- `scripts/`: data preparation, tokenizer training, fine-tuning, pruning, evaluation, CTranslate2 export and inference scripts.
- `data/` is reserved for local training and evaluation datasets. The datasets are excluded from this repository. Review the licenses of the original OPUS, News Commentary, FLORES and WMT data before redistribution.
- `tokenizer/`: shared byte-level BPE tokenizer training artifacts used by the experimental tiny scratch model.
- `reports/es-en-analysis-v3.html`: interactive quality/speed report.
- `artifacts/es-en-translate/`: lightweight inference wrapper, requirements, licenses, benchmark JSON and evaluation summaries. Model weight directories are intentionally not included here; they are packaged separately.

## Final model packages

The recommended v3 weights are packaged separately:

- `es-en-translate-tiny-v3.zip`
- `es-en-translate-small-v3.zip`
- `es-en-translate-base-v3.zip`

Each model zip contains both directions in Hugging Face safetensors format under `hf/` and CTranslate2 int8 exports under `ctranslate2/`.

## Training environment used

- Python 3.10
- torch 2.5.1+cu121
- transformers 4.46.3
- datasets 3.1.0
- sentencepiece 0.2.0
- sacrebleu 2.4.3
- ctranslate2 4.5.0
- accelerate 1.1.1

Hardware used for the final round: Intel Xeon Platinum 8259CL with 8 cores and NVIDIA Tesla T4 16 GB.

## Quick inference

After unpacking a model zip:

```bash
pip install ctranslate2 sentencepiece
python artifacts/es-en-translate/translate.py \
  --model es-en-translate-base-v3/ctranslate2/base-en-es-int8 \
  --text "Hello world. How are you?"
```

The inference wrapper automatically adds the required target-language prefix for the base models. Use `--beam-size 1` for lower latency or the default beam size 2 for balanced quality/speed.

## Notes on evaluation

- FLORES-200 devtest: 1012 sentences per direction. Students were adapted with FLORES dev, not devtest.
- WMT24++ es-MX: 959 sentences per direction, not used for training; includes social, literary, news and speech.
- OPUS test: 300 sentences per direction, close to the training distribution and therefore optimistic.

The base student exceeds Hy-MT3-1.8B on FLORES devtest in both directions, but Hy-MT3-1.8B remains stronger on WMT24++ es-MX by roughly 3 BLEU. That gap is the clearest remaining generalization limit.
