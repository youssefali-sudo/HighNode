# HighNode synthetic seed corpus

This is a small, deterministic, locally authored seed dataset for validating the HighNode data pipeline. It contains 128 examples: 96 train, 16 validation, and 16 test. The examples cover elementary arithmetic, Boolean AND, and uppercase string transformation in Arabic and English.

- License: CC0-1.0 for these original synthetic examples.
- No third-party corpus was downloaded or copied.
- The examples are intentionally simple and repetitive; they are **not** a general-purpose pretraining corpus and cannot establish broad model capability.
- The held-out validation and test files must remain separate from training.
- The registry records declared rights metadata; it is not an independent legal audit.

## Files

- `train.jsonl`: 96 records
- `validation.jsonl`: 16 records
- `test.jsonl`: 16 records
- `registry.json`: rights-gated catalog input (declares both `ar` and `en`)

The dataset is committed as data, not as a trained checkpoint. Run the catalog, corpus audit, sharding, and tokenizer token-count tools before any training run.
