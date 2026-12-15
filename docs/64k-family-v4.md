# 64k-class tiny/small/base continuation

This document records the first large-vocabulary continuation of the original three-model Spanish-English family after the 32k web-v2 experiment.

## Scope and vocabulary note

The goal was to preserve the large-vocabulary quality ceiling before attempting any new compression. tiny and small retain their 65,001-piece shared vocabularies. base retains the original pretrained OPUS directional vocabularies: 54,660 pieces EN→ES and 54,729 pieces ES→EN. A strict shared 64k vocabulary for base would require embedding surgery or retraining and is intentionally not part of this first iteration.

## Recipe

- initialization: `es-en-translate-{tiny,small,base}-v3` directional checkpoints;
- data: `hybrid120k_shuffled.jsonl`, a shuffled diverse mix of News Commentary, COMET-filtered OPUS and FLORES-style parallel data;
- 300 steps per direction;
- max source/target length: 96 tokens;
- learning rate: 1e-5, inverse-sqrt schedule, 30 warmup steps;
- batch size: tiny 48, small 32, base 16;
- export: CTranslate2 int8, beam 2 for evaluation.

The short continuation is deliberate. The v3 models were already trained; this round adapts them to longer/diverse examples without overwriting their original OPUS behavior.

## Results

WMT24++ es-MX, all 959 rows per direction:

| Model | EN→ES before/after | ES→EN before/after |
|---|---:|---:|
| tiny | 29.40 / 30.50 | 31.38 / 31.30 |
| small | 35.94 / 36.45 | 35.88 / 36.16 |
| base | 35.61 / 36.40 | 36.93 / 37.09 |

FLORES devtest, all 1012 rows per direction:

| Model | EN→ES before/after | ES→EN before/after |
|---|---:|---:|
| tiny | 23.14 / 23.44 | 24.57 / 24.75 |
| small | 27.10 / 27.11 | 27.74 / 27.56 |
| base | 28.34 / 28.65 | 30.70 / 30.57 |

OPUS300 is essentially unchanged. The small EN→ES drop is 0.30 BLEU and base EN→ES 0.58 BLEU, while WMT improves more than that. ES→EN remains stable or improves slightly. This is a good first iteration because the external long-text distribution improves without a meaningful broad-quality regression.

GPU throughput measured during the final FLORES CTranslate2 evaluation is indicative only, but the architecture is unchanged from v3: tiny about 260-278 sentences/s, small about 219-233, base about 159-160 on the T4 with batch 128 and beam 2.

## Reproduction commands

The exact trainer is `scripts/finetune_opus.py`. Example EN→ES small command:

```bash
python scripts/finetune_opus.py \
  --model <small-en-es-v3-checkpoint> \
  --direction en-es \
  --train-file data/hybrid120k_shuffled.jsonl \
  --valid-file data/validation.jsonl \
  --output-dir runs/64k-small300-enes \
  --max-pairs 15000 \
  --max-steps 300 \
  --max-len 96 \
  --batch-size 32 \
  --eval-batch-size 32 \
  --lr 1e-5 \
  --warmup-steps 30 \
  --save-steps 300 \
  --eval-steps 300 \
  --logging-steps 100 \
  --num-workers 4
```

Use the corresponding directional checkpoint and `--direction es-en` for the reverse direction. tiny used batch 48 and `--max-pairs 30000`; base used batch 16 and `--max-pairs 10000`.
