#!/usr/bin/env bash
set -euo pipefail

: "${SUPY_MODEL_PATH:?Set SUPY_MODEL_PATH to a local model directory}"
: "${SUPY_TOKENIZER_PATH:?Set SUPY_TOKENIZER_PATH to a local tokenizer directory}"
: "${SUPY_TRAIN_FILE:?Set SUPY_TRAIN_FILE to a validated train JSONL file}"
: "${SUPY_OUTPUT_DIR:?Set SUPY_OUTPUT_DIR to persistent checkpoint storage}"

NPROC_PER_NODE="${NPROC_PER_NODE:-2}"
if ! [[ "$NPROC_PER_NODE" =~ ^[1-9][0-9]*$ ]]; then
  echo "NPROC_PER_NODE must be a positive integer" >&2
  exit 2
fi

python -c 'import torch; assert torch.cuda.is_available(), "CUDA is required"; assert torch.cuda.device_count() >= int(__import__("os").environ["NPROC_PER_NODE"]), "Not enough visible CUDA devices"'   NPROC_PER_NODE="$NPROC_PER_NODE"

exec torchrun --standalone --nnodes=1 --nproc_per_node="$NPROC_PER_NODE" -m training.train   --model "$SUPY_MODEL_PATH"   --tokenizer "$SUPY_TOKENIZER_PATH"   --train-file "$SUPY_TRAIN_FILE"   --output "$SUPY_OUTPUT_DIR"   --gradient-checkpointing   --bf16   --fsdp full_shard   --fsdp-config configs/training/fsdp-single-node.json   --resume-from-checkpoint latest   "$@"
