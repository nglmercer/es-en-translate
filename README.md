# ES–EN Translate

Training, evaluation and deployment files for the Spanish-English translation students trained in this project.

## Contents

- `scripts/`: data preparation, tokenizer training, fine-tuning, pruning, evaluation, CTranslate2 export and inference scripts.
- `data/` is reserved for local training and evaluation datasets. The datasets are excluded from this repository. Review the licenses of the original OPUS, News Commentary, FLORES and WMT data before redistribution.
- `tokenizer/`: shared byte-level BPE tokenizer training artifacts used by the experimental tiny scratch model.
- `reports/es-en-analysis-v3.html`: interactive quality/speed report. `reports/es-en-v67-results.html`: v67 family results report.
- `release/`: v67 release notes and full metrics (`metrics.json`).
- `artifacts/es-en-translate/`: lightweight inference wrapper, requirements, licenses, benchmark JSON and evaluation summaries. Model weight directories are intentionally not included here; they are packaged separately.

## Models on Hugging Face

[Compare quality and throughput](https://nglmercer.github.io/es-en-translate/) across both directions. Each repository includes Transformers safetensors and a CTranslate2 INT8 export.

| Model | English → Spanish | Spanish → English |
| --- | --- | --- |
| Tiny v67 | [EN → ES](https://huggingface.co/melser/es-en-translate-tiny-en-es-v67) | [ES → EN](https://huggingface.co/melser/es-en-translate-tiny-es-en-v67) |
| Small v67 | [EN → ES](https://huggingface.co/melser/es-en-translate-small-en-es-v67) | [ES → EN](https://huggingface.co/melser/es-en-translate-small-en-es-v67) |
| Base v67 | [EN → ES](https://huggingface.co/melser/es-en-translate-base-en-es-v67) | [ES → EN](https://huggingface.co/melser/es-en-translate-base-es-en-v67) |
| Tiny v3 | [EN → ES](https://huggingface.co/melser/es-en-translate-tiny-en-es-v3) | [ES → EN](https://huggingface.co/melser/es-en-translate-tiny-es-en-v3) |
| Small v3 | [EN → ES](https://huggingface.co/melser/es-en-translate-small-en-es-v3) | [ES → EN](https://huggingface.co/melser/es-en-translate-small-es-en-v3) |
| Base v3 | [EN → ES](https://huggingface.co/melser/es-en-translate-base-en-es-v3) | [ES → EN](https://huggingface.co/melser/es-en-translate-base-es-en-v3) |

## Benchmark website and local browser translation

The Vue 3 and TypeScript app reads [benchmarks.json](artifacts/es-en-translate/benchmarks.json) at build time. Run `npm ci` and `npm run dev` in `web/`. To check the production build, run `npm run build`, `npx playwright install chromium` and `npm test`. GitHub Pages serves the contents of `web/dist/` from the `gh-pages` branch.

The site also includes an in-browser translation demo using Transformers.js, ONNX Runtime Web and web-specific 48k-vocabulary directional exports. The default path is int8 WASM in a worker; cross-origin isolation is enabled through headers or the bundled service worker, which also transparently decompresses lossless gzip ONNX downloads when `.onnx.gz` artifacts are published. See [docs/web-runtime.md](docs/web-runtime.md) for measurements, quality tradeoffs, conversion commands and the exact model layout that must be published separately.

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

From the project root, download just the English to Spanish Base INT8 export:

```bash
pip install -r artifacts/es-en-translate/requirements.txt huggingface_hub
hf download melser/es-en-translate-base-en-es-v67 --include "ctranslate2/base-en-es-int8/*" --local-dir es-en-translate-base-v67
python artifacts/es-en-translate/translate.py \
  --model es-en-translate-base-v67/ctranslate2/base-en-es-int8 \
  --text "Hello world. How are you?"
```

The inference wrapper automatically adds the required target-language prefix for the base models. Use `--beam-size 1` for lower latency or the default beam size 2 for balanced quality/speed.

## Notes on evaluation

- FLORES-200 devtest: 1012 sentences per direction. Students were adapted with FLORES dev, not devtest.
- WMT24++ es-MX: 959 sentences per direction, not used for training; includes social, literary, news and speech.
- OPUS test: 300 sentences per direction, close to the training distribution and therefore optimistic.

The base student exceeds Hy-MT3-1.8B on FLORES devtest in both directions, but Hy-MT3-1.8B remains stronger on WMT24++ es-MX by roughly 3 BLEU. That gap is the clearest remaining generalization limit.
