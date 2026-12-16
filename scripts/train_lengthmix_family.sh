#!/usr/bin/env bash
# Train the validated lengthmix continuation for one model/direction.
# Example: bash scripts/train_lengthmix_family.sh release64k/hf/small-en-es en-es small enes
set -euo pipefail

MODEL=${1:?model path}
DIRECTION=${2:?en-es or es-en}
TIER=${3:?tiny small base}
TAG=${4:?enes or esen}
DATA=${DATA:-data/hybrid_lengthmix25.jsonl}
OUT=${OUT:-runs/longmix-${TIER}-${TAG}}
STEPS=${STEPS:-300}
LR=${LR:-5e-6}

BATCH=16
case "$TIER" in
  tiny) BATCH=24 ;;
  small) BATCH=16 ;;
  base) BATCH=8 ;;
esac

python3 scripts/finetune_opus.py \
  --model "$MODEL" \
  --direction "$DIRECTION" \
  --train-file "$DATA" \
  --valid-file data/validation.jsonl \
  --output-dir "$OUT" \
  --max-pairs 25000 \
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
