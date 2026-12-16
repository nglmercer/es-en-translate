#!/usr/bin/env bash
# Train the QE-filtered social adaptation phase from a lengthmix checkpoint.
# The validated base recipe was 300 steps at lr 5e-6 plus a 500-step continuation at lr 3e-6.
# Example: bash scripts/train_social_adaptation.sh release65/hf/small-en-es en-es small enes
set -euo pipefail

MODEL=${1:?model path}
DIRECTION=${2:?en-es or es-en}
TIER=${3:?tiny small base}
TAG=${4:?enes or esen}
DATA=${DATA:-data/social_qe_loose_mix_${TAG}24k.jsonl}
OUT=${OUT:-runs/socialqeloose-${TIER}-${TAG}}
LR=${LR:-5e-6}

BATCH=16
DEFAULT_STEPS=300
case "$TIER" in
  tiny) BATCH=24 ;;
  small) BATCH=16 ;;
  base) BATCH=6; DEFAULT_STEPS=800 ;;
esac
STEPS=${STEPS:-$DEFAULT_STEPS}
MAXPAIRS=25000
if [ "$DIRECTION" = "es-en" ]; then MAXPAIRS=24000; fi

python3 scripts/finetune_opus.py \
  --model "$MODEL" \
  --direction "$DIRECTION" \
  --train-file "$DATA" \
  --valid-file data/validation.jsonl \
  --output-dir "$OUT" \
  --max-pairs "$MAXPAIRS" \
  --max-steps "$STEPS" \
  --max-len 192 \
  --batch-size "$BATCH" \
  --eval-batch-size "$BATCH" \
  --lr "$LR" \
  --warmup-steps 30 \
  --save-steps "$STEPS" \
  --eval-steps "$STEPS" \
  --logging-steps 100 \
  --num-workers 4
