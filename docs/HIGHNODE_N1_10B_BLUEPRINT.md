# HighNode 10B Dense Blueprint

**Status: architecture proposal only — not trained, not benchmarked, not release-ready.**

## Target configuration

The reference configuration is `configs/model/HighNode-10b-dense.json`:

| Component | Setting |
|---|---:|
| Architecture | Decoder-only dense Transformer |
| Hidden width | 5,120 |
| Layers | 32 |
| Attention heads | 40 |
| Key/value heads | 8 (GQA) |
| Head dimension | 128 |
| MLP width | 15,104 (SwiGLU/Llama-style) |
| Vocabulary target | 64,000 |
| Context target | 4,096 |
| Embeddings | Untied input/output |
| Estimated parameters | 10,092,876,800 (~10.093B) |

The count uses the repository's explicit Llama-style, no-bias parameter estimator. It excludes non-parameter buffers and may differ from a concrete implementation if its layers, biases, embedding tying, or architecture change. Recheck it whenever the config changes:

```bash
python scripts/inspect_model_config.py \
  --config configs/model/HighNode-10b-dense.json \
  --min-parameters 10000000000 \
  --max-parameters 10200000000
```

## Memory arithmetic (weights only)

| Format | Approximate raw weight storage |
|---|---:|
| FP32 | 40.37 GB |
| BF16 / FP16 | 20.19 GB |
| INT8 | 10.09 GB |
| INT4 | 5.05 GB |

These are decimal, idealized weight-only estimates. Real storage and runtime memory are higher due to quantization scales/metadata, allocator overhead, activations, KV cache, temporary buffers and framework/runtime state. Quantization formats are not implemented or validated merely by listing these estimates.

## Training reality

A 10B model cannot be responsibly trained by the repository's current free CPU GitHub Actions workflows. Full pretraining needs a large, legally documented corpus and accelerator infrastructure. Adam-style optimizer states, gradients, activations and intermediate buffers make training memory substantially larger than the weight-only figures. Actual requirements depend on sequence length, batch size, optimizer, sharding, checkpointing and hardware.

The current `training/train.py` is a single-process Hugging Face Trainer path. **Distributed FSDP/DeepSpeed training, multi-node orchestration, resume/recovery testing, GPU profiling and large-scale data streaming are not implemented by this blueprint.** Do not launch this 10B config through the existing CPU workflows.

## Staged implementation gates

1. **Architecture validation:** parameter-count check, shape checks, config/model parity and a tiny structural test. No 10B weight allocation in ordinary CI.
2. **Tokenizer and corpus readiness:** train a HighNode-owned tokenizer on approved, representative Arabic (MSA and Egyptian), English and code data. Track provenance, licenses, deduplication and contamination-safe splits.
3. **Distributed trainer engineering:** add and test a GPU-only sharded training backend, gradient accumulation, mixed precision, activation checkpointing, checkpoint resumption, failure recovery and deterministic manifests. This is future work.
4. **Compute qualification:** publish actual accelerator type/count, usable memory, interconnect, storage throughput, training tokens, sequence length, batch and measured throughput before any full run.
5. **Small-scale validation:** validate the trainer on tiny and intermediate models before a 10B allocation. Keep held-out test data untouched until final evaluation.
6. **Pretraining and post-training:** only use approved data; report tokens, steps, loss curves, validation, safety tuning and independent evaluations.
7. **Release gate:** verify checkpoint integrity, tokenizer compatibility, reproducible local inference, Arabic/English/code evaluations, safety, latency and memory. No capability or competitor-parity claims without evidence.

## Independence boundary

HighNode will create its own tokenizer, datasets and weights. Using open-source training libraries as software infrastructure does not mean using another model's pretrained weights. No pretrained model checkpoint or remote inference API is part of this target. If the project later requires a fully self-written training stack, that is a separate engineering milestone.

## Current evidence

The existing 3.08M-parameter synthetic multi-domain experiment is a pipeline baseline only (12.38% exact match on its documented held-out synthetic set). It is not evidence that the 10B architecture has been trained or that the project has general assistant capability.
