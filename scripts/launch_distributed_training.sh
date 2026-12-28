#!/usr/bin/env bash
set -euo pipefail

: "${SUPY_MODEL_PATH:?Set SUPY_MODEL_PATH to a local model directory}"
: "${SUPY_TOKENIZER_PATH:?Set SUPY_TOKENIZER_PATH to a local tokenizer directory}"
: "${SUPY_TRAIN_FILE:?Set SUPY_TRAIN_FILE to a validated train JSONL file}"
: "${SUPY_OUTPUT_DIR:?Set SUPY_OUTPUT_DIR to persistent checkpoint storage}"

NPROC_PER_NODE="${NPROC_PER_NODE:-2}"
SUPY_PRECISION="${SUPY_PRECISION:-bf16}"
if ! [[ "$NPROC_PER_NODE" =~ ^[1-9][0-9]*$ ]]; then
  echo "NPROC_PER_NODE must be a positive integer" >&2
  exit 2
fi
if [[ "$SUPY_PRECISION" != "bf16" && "$SUPY_PRECISION" != "fp16" ]]; then
  echo "SUPY_PRECISION must be bf16 or fp16" >&2
  exit 2
fi

NPROC_PER_NODE="$NPROC_PER_NODE" SUPY_PRECISION="$SUPY_PRECISION" python -c '
import os, torch
assert torch.cuda.is_available(), "CUDA is required"
assert torch.cuda.device_count() >= int(os.environ["NPROC_PER_NODE"]), "Not enough visible CUDA devices"
if os.environ["SUPY_PRECISION"] == "bf16":
    assert torch.cuda.is_bf16_supported(), "GPU does not support BF16; set SUPY_PRECISION=fp16"
'

PRECISION_FLAG="--bf16"
if [[ "$SUPY_PRECISION" == "fp16" ]]; then
  PRECISION_FLAG="--fp16"
fi

ARGS=(
  --model "$SUPY_MODEL_PATH"
  --tokenizer "$SUPY_TOKENIZER_PATH"
  --train-file "$SUPY_TRAIN_FILE"
  --output "$SUPY_OUTPUT_DIR"
  --gradient-checkpointing
  "$PRECISION_FLAG"
  --fsdp full_shard
  --fsdp-config configs/training/fsdp-single-node.json
)
if [[ "${SUPY_RESUME:-0}" == "1" ]]; then
  ARGS+=(--resume-from-checkpoint latest)
fi

exec torchrun --standalone --nnodes=1 --nproc_per_node="$NPROC_PER_NODE" -m training.train "${ARGS[@]}" "$@"
