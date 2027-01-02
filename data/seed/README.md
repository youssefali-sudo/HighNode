# HighNode synthetic seed corpus

This is a small, deterministic, locally authored seed dataset for validating the HighNode data pipeline. It contains 640 examples: 512 train, 64 validation, and 64 test. The examples cover arithmetic, Boolean logic (AND/OR/XOR), string transformations, and simple Python output in Arabic and English.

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

Regenerate the exact committed files with `python scripts/generate_seed_corpus.py`; CI checks that regeneration produces no diff.
