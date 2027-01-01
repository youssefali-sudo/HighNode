# HighNode n-1 — staged 1B research plan

**Status: architecture and engineering plan only. No 1B weights have been trained.**

## Target configuration

The initial dense 1B-class candidate is defined in `configs/model/highnode-1b-dense.json`:

- Decoder-only Llama-family transformer with grouped-query attention and SwiGLU MLP.
- 32,000-token vocabulary; 2,048 hidden width; 20 layers.
- 16 query heads and 4 key/value heads.
- 4,096-token context target.
- Untied input embeddings and output head.

Always run the parameter counter before building. The exact count is computed by the repository's accounting utility; the "1B" label is a rounded research class, not a measured checkpoint size.

```bash
python scripts/inspect_model_config.py --config configs/model/highnode-1b-dense.json
python scripts/estimate_model_memory.py --config configs/model/highnode-1b-dense.json --sequence-length 2048 --batch-size 1 --dtype bf16 --training
```

Memory estimates are planning estimates, not guarantees. Actual training needs additional headroom for fragmentation, dataloader buffers, activations, optimizer implementation, and checkpointing.

## Required stages

1. **Tokenizer gate:** train and validate a 32k tokenizer on licensed, deduplicated Arabic (including Egyptian), English, mathematics, science, and code data. Freeze its exact revision before model construction.
2. **Data gate:** document licenses, provenance, language/domain balance, deduplication, contamination checks, and train/validation/test isolation. Do not promote synthetic smoke data as pretraining corpus.
3. **Tiny parity gate:** verify model forward/backward, loss decrease on a tiny fixture, save/reload parity, deterministic resume, and inference output before scaling.
4. **Intermediate gate:** run controlled 50M–150M experiments to measure tokens/sec, peak memory, validation loss, and stability. Keep manifests and checkpoint hashes.
5. **1B preflight:** require qualified multi-GPU hardware, validated FSDP or equivalent sharding, mixed precision, activation checkpointing, optimizer-state sharding, gradient accumulation, and tested recovery.
6. **Pretraining:** only begin after the prior gates pass and compute/data are explicitly available. Track token count, throughput, loss curves, evaluation, and failures.
7. **Instruction tuning and safety:** use curated conversational data, assistant-only loss where appropriate, held-out Arabic/Egyptian evaluations, refusal/safety tests, and regression suites.
8. **Release gate:** publish weights only with a model card, dataset/licensing summary, reproducible evaluation, known limitations, and verified inference instructions.

## Hardware and compute reality

A 1B model's weights alone require roughly 2 GB in BF16 (or 4 GB in FP32), before activations, gradients, optimizer states, temporary buffers, and runtime overhead. Full training therefore needs substantially more memory; a single free CPU runner or tablet is not a realistic training environment. Parameter-efficient methods can reduce some costs but do not replace the need for a suitable base checkpoint and compute.

Do not run random initialization of this configuration as a substitute for training. A randomly initialized checkpoint is not a useful conversational model. Keep the current 3.08M experiment as a pipeline test until a real training run produces a validated checkpoint.

## Success criteria

- Exact parameter count and config hash recorded.
- Tokenizer vocabulary and model embeddings match.
- Training and validation curves are reproducible.
- Held-out Arabic, Egyptian Arabic, English, reasoning, math, science, and coding evaluations improve over the baseline.
- Checkpoint loads through the local-only runtime with no remote fallback.
- The API reports the exact local model identity and checkpoint manifest.
