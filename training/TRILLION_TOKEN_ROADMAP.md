# HighNode — trillion-token research roadmap

**Target definition:** one trillion (1,000,000,000,000) training tokens processed across a documented training run. This is not one trillion records, and it is not a claim that this target has been reached.

## Current status

- No trillion-token corpus is currently present in this repository.
- No trillion-token training run has started or completed.
- The existing 3.08M-parameter CPU checkpoint is a pipeline experiment, not a foundation model.
- The 1B and 10B configurations are architecture plans, not trained weights.
- The GPU pilot requires a properly provisioned self-hosted CUDA runner and is not a trillion-token training system.

## Scale arithmetic

Ignoring pauses and data-loading bottlenecks, processing 1T tokens takes approximately:

| Sustained throughput | Continuous time |
| ---: | ---: |
| 10,000 tokens/second | 3.17 years |
| 100,000 tokens/second | 115.7 days |
| 1,000,000 tokens/second | 11.6 days |

These are arithmetic estimates, not measured HighNode throughput. Real runs need extra time for evaluation, checkpointing, failures, restarts and data preparation.

## Required gates before any large run

1. **Corpus provenance:** every source must have documented origin, license, permitted use, language and domain metadata. Exclude sources whose rights or terms are unclear.
2. **Quality:** validate records, remove exact and near duplicates, filter malformed or low-quality material, and preserve source-level audit trails.
3. **Isolation:** establish train, validation and test splits before training; prevent document and benchmark contamination.
4. **Tokenizer:** train and freeze a tokenizer on the approved corpus; record its hash and vocabulary/model compatibility.
5. **Scale tests:** profile data loading, tokens/second, accelerator memory, communication, checkpoint duration and recovery on small and intermediate runs.
6. **Distributed training:** validate sharded model/optimizer state, multi-node communication, fault recovery and deterministic resume on the actual target hardware.
7. **Evaluation:** measure held-out Arabic (including Egyptian), English, code, mathematics, science and reasoning tasks. Report results by domain and language.
8. **Release:** publish reproducible manifests, data summaries, model card, evaluation and limitations.

## Streaming data preparation

The new training/shard_jsonl.py tool streams an existing JSONL file into bounded shards and writes SHA-256 checksums. It does not download, invent, license, deduplicate or certify data, and it does not train model weights.

Example:

```bash
python -m training.shard_jsonl \
  --input build/data/approved-train.jsonl \
  --output-dir build/data/train-shards \
  --records-per-shard 100000
```

Use a new empty output directory. Keep the manifest with the corpus snapshot. A shard manifest is an inventory, not proof of dataset quality.

## Stop conditions

Do not start a large run if corpus licensing is unresolved, the validation split is contaminated, the tokenizer/model contract fails, the distributed checkpoint cannot resume, or the hardware budget has not been measured. Never report a target token count as completed unless the training manifest records actual processed tokens and the corresponding checkpoint is verified.


## Implemented next-stage controls

The repository now includes a rights-gated source registry/catalog builder (`training.corpus_catalog`) and a local exact-tokenizer corpus counter (`training.count_corpus_tokens`). The catalog requires source origin, license, explicit rights-review and training-permission declarations, timezone-aware retrieval time, language/domain/split, and a local file. It verifies row metadata and SHA-256 hashes without fetching data. The token counter uses the same chat renderer as the trainer and a local tokenizer only. Neither tool claims the corpus is trillion-token scale or that those tokens have been processed by training.


## Initial committed seed data (2027-01-02)

`data/seed/` now contains 640 original synthetic examples (512 train / 64 validation / 64 test) in Arabic and English, declared CC0-1.0. The examples cover arithmetic, Boolean logic (AND/OR/XOR), string transformations, and simple Python output. They make the data pipeline executable and provide a small smoke/bootstrapping corpus only; they do not materially approach the trillion-token target or support claims of broad model capability. CI validates all splits and builds a checksum-backed rights catalog.

The corpus is reproducible via `scripts/generate_seed_corpus.py`; CI verifies that regeneration leaves the committed JSONL files unchanged.
