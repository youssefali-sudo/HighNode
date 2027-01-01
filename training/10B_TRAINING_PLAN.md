# 10B training plan — gated, not executable yet

This document is a requirements plan, not a ready-to-run distributed training command.

## Current blockers

- No approved large-scale Arabic/Egyptian/English/code pretraining corpus.
- No HighNode tokenizer trained and validated for the proposed 64k vocabulary.
- Current trainer is single-process; distributed sharding and multi-node recovery are not implemented.
- No qualified GPU cluster or measured throughput/memory profile.
- No 10B checkpoint, pretraining run, instruction tuning, or safety tuning.

## Required engineering work

- Implement a dedicated distributed backend (FSDP or an equivalently validated sharding strategy) behind a separate entry point.
- Add mixed precision, activation checkpointing, gradient accumulation, optimizer-state sharding, gradient clipping and robust checkpoint/resume.
- Add streaming data loading with deterministic shard assignment, provenance, deduplication and split isolation.
- Test numerical stability and checkpoint parity at tiny/intermediate scale before large allocation.
- Record hardware inventory, software versions, seeds, data hashes, token counts, optimizer settings, throughput, peak memory, validation curves and failures in every run manifest.
- Add preflight checks that reject CPU-only execution for the 10B target and reject tokenizer/model vocabulary mismatches.
- Benchmark inference separately; training feasibility does not imply practical local inference.

## Safe current commands

Only inspect the architecture in ordinary CI or a tablet-based workflow:

```bash
python scripts/inspect_model_config.py \
  --config configs/model/highnode-10b-dense.json \
  --min-parameters 10000000000 \
  --max-parameters 10200000000
```

Do not run `model/build_model.py` on this config on a free runner or low-memory device. It allocates the full randomly initialized model and does not train it.
