# HighNode training

The long-term model program is **HighNode n-1**. Its staged data, tokenizer, pretraining, post-training, evaluation, and release gates are documented in [HighNode n-1 Master Plan](HighNode_1_MASTER_PLAN.md). Do not skip the data and benchmark gates to jump directly to a larger random model.

The repository currently has three distinct model configurations:

- `highnode-base.json`: a research target in the 1.5B–3B parameter range. It is a configuration, not a trained checkpoint.
- `highnode-tiny-smoke.json`: a tiny CPU model used to verify that tokenizer creation, model initialization, optimization, validation, and checkpoint export work end to end.
- `highnode-10b-dense.json`: a ~10.093B dense GQA architecture blueprint only. Do not allocate it on free CPU CI or low-memory devices; it is not trained. See [`10B_TRAINING_PLAN.md`](10B_TRAINING_PLAN.md).

The GitHub Actions smoke run trains the tiny model for 20 epochs on the four synthetic CC0-1.0 examples in `training/smoke/train.jsonl`, with two separate validation examples. This intentionally tiny corpus is only pipeline test data. Repeated training on it will overfit and does not create a broadly useful assistant.

## Run locally

Install the training extra, then build a tokenizer from an approved local corpus, make the model vocabulary match the tokenizer, initialize the selected model config, and run `training/train.py`. See the commands below for the actual-data preflight:

```bash
python -m training.readiness \
  --model-config configs/model/highnode-base.json \
  --train-file build/data/train.jsonl \
  --validation-file build/data/validation.jsonl \
  --min-parameters 1500000000 \
  --max-parameters 3000000000
```

Before sharding or training a large corpus, run the disk-backed audit. It validates every record, reports license/source/language/split counts, and detects exact duplicate conversations without retaining all hashes in RAM:

```bash
python -m training.audit_corpus \
  --input build/data/train.jsonl \
  --database build/audits/train-dedup.sqlite3 \
  --expected-split train \
  --output build/audits/train-report.json
```

The SQLite index is an audit artifact, not training data. Use a fresh database path for each run; existing files are never overwritten. Exact duplicate detection does not identify paraphrases or prove license compliance. Review source terms and provenance independently.

For large JSONL inputs, split the corpus into bounded files without loading the full corpus into RAM, then train from the verified manifest:

```bash
python -m training.shard_jsonl \
  --input build/data/train.jsonl \
  --output-dir build/data/train-shards \
  --records-per-shard 100000

python -m training.train \
  --model build/model \
  --tokenizer build/tokenizer \
  --shard-manifest build/data/train-shards/manifest.json \
  --validation-file build/data/validation.jsonl \
  --output build/checkpoints/highnode-n1 \
  --gradient-checkpointing \
  --resume-from-checkpoint latest
```

For corpora that should be tokenized on demand, enable the opt-in streaming path with a finite step budget:

```bash
python -m training.train \
  --model build/model \
  --tokenizer build/tokenizer \
  --shard-manifest build/data/train-shards/manifest.json \
  --validation-file build/data/validation.jsonl \
  --output build/checkpoints/highnode-n1-stream \
  --streaming \
  --max-steps 10000 \
  --gradient-checkpointing
```

Streaming mode uses the Hugging Face IterableDataset JSON loader and applies chat rendering/tokenization on iteration, rather than materializing the complete tokenized dataset. A positive `--max-steps` is mandatory because an iterable input has no reliable epoch length. Streaming checkpoint resume is deliberately rejected until data-position and worker-state restoration have been validated. The local shard manifest is still fully checked for hashes, structure, and counts before training; streaming reduces tokenized-dataset memory use, not the cost of that integrity scan. The stream currently traverses shards in source order; it does not yet provide a validated global shuffle or distributed resume guarantee.

The trainer verifies every shard's path, checksum, byte count, record count, JSONL structure, and declared split before loading it. The manifest is an integrity index, not a license or quality certificate. The run manifest also records deterministic post-truncation input-token counts for train and validation, supervised-token counts when assistant-only loss is enabled, and a fingerprint of the prepared token rows. These counts describe the dataset passed to Trainer; they are not a claim of tokens-per-second throughput or a trillion-token training run.

Do not run the 1.5B–3B configuration on a free CPU CI runner: it is likely to exceed available RAM/time and is not a responsible way to claim training. Real training requires a large, documented, properly licensed corpus and accelerator resources sized for the model. No external pretrained weights or remote model downloads are used by this project.

Every checkpoint must retain its HighNode training manifest (`highnode_training_run.json`), tokenizer provenance (`highnode_tokenizer_run.json`), dataset hashes, validation results, and evaluation report. A successful smoke workflow is not a production release or evidence of language capability.


## HighNode GPU pilot

The manual workflow `.github/workflows/gpu-pilot-training.yml` is an opt-in pilot for a **self-hosted Linux x64 runner with CUDA**. It does not consume a hosted GPU quota and it does not start automatically. The runner must be registered with the custom label `highnode-gpu`; approved dataset JSONL files and a matching tokenizer must already exist at runner-local paths.

The workflow deliberately rejects model configurations above 100 million parameters. It validates the train/validation split, checks tokenizer vocabulary parity, records the CUDA device, trains, verifies finite safetensors weights, and uploads a research artifact. This is a small-scale GPU pipeline check, **not** the 1B pretraining path. The current FSDP initialization path is not yet a validated large-model training route.

Example runner-local layout:

```text
/opt/highnode-data/
  tokenizer/
  train.jsonl
  validation.jsonl
```

The workflow is manual-only. Never expose a self-hosted runner to untrusted pull-request workflows. For a future 1B GPU run, first implement and profile sharded/meta-device initialization, distributed checkpoint save/restore, and a hardware-specific memory plan.

## Optimizer controls

The training CLI records and exposes warmup ratio, learning-rate scheduler (`linear`, `cosine`, or `cosine_with_restarts`), and maximum gradient norm. The multi-domain CPU experiment uses a short 3% warmup, cosine decay, and gradient clipping at 1.0. These are reproducible baseline settings, not proven optimal hyperparameters. Compare changes on validation data only and keep the test split untouched until final evaluation.


## Memory planning (estimate only)

Before selecting a model or hardware, run:

```bash
python scripts/estimate_model_memory.py \
  --config configs/model/highnode-10b-dense.json \
  --sequence-length 2048 \
  --batch-size 1 \
  --dtype bf16 \
  --training \
  --memory-budget-gib 80
```

The estimator separates weights, gradients, Adam moments, mixed-precision master
weights, KV cache and a coarse activation allowance, then adds 20% headroom.
It is a planning estimate, not a guarantee or a hardware benchmark. Actual peak
memory depends on kernels, optimizer, checkpointing, sharding and runtime buffers.
A configuration file is not a trained checkpoint.


## Train/validation/test leakage audit

Before a benchmark or training run, audit the three splits together:

```bash
python -m training.audit_splits \
  --train build/data/train.jsonl \
  --validation build/data/validation.jsonl \
  --test build/data/test.jsonl \
  --database build/audits/split-leakage.sqlite3 \
  --output build/audits/split-leakage.json
```

The audit uses a disk-backed SQLite index and compares normalized conversations (Unicode NFKC plus whitespace collapse while preserving message roles and language). It fails on malformed rows, declared-split mismatches, and exact normalized duplicates that cross split boundaries. It reports within-split duplicates separately. This does not detect paraphrases, near-duplicates, benchmark contamination, or establish data quality and rights. Use a new database path per run; existing audit databases are never overwritten. CI runs this gate against the committed seed train/validation/test splits.

## Rights-gated corpus catalog and exact tokenizer counts

Before combining independently sourced corpora, create a registry JSON. Each source must declare its HTTPS origin, exact license, rights review, explicit permission for model training, retrieval timestamp with timezone, local JSONL path, language, domain, and split. A source is rejected unless both rights booleans are explicitly true. This is an auditable declaration, not legal advice or independent verification of the source's claims.

Example registry (paths are relative to the registry file):

```json
{
  "format": "highnode_source_registry_v1",
  "sources": [{
    "source_id": "my-approved-source",
    "name": "Dataset name",
    "url": "https://example.org/dataset",
    "license": "CC0-1.0",
    "rights_reviewed": true,
    "training_allowed": true,
    "retrieved_at": "2027-01-02T00:00:00Z",
    "path": "data/train.jsonl",
    "language": "ar",
    "domain": "general",
    "split": "train"
  }]
}
```

Build a deterministic, checksum-backed catalog:

```bash
python -m training.corpus_catalog --registry build/registry.json --output build/catalog.json
```

The catalog verifies every JSONL row against the declared source, license, language, and split; rejects path traversal and unapproved rights declarations; and records source hashes, byte sizes, and record counts. It does not download third-party datasets or make legal determinations.

Count tokens using the exact local tokenizer and the same HighNode chat renderer as training:

```bash
python -m training.count_corpus_tokens --shard-manifest build/data/train-shards/manifest.json --tokenizer build/tokenizer --max-length 2048 --output build/train-token-count.json
```

The counter accepts repeated `--input` arguments or a verified `--shard-manifest`; it validates each shard manifest and reports per-file plus aggregate untruncated and post-truncation input-token totals. It is not optimizer-processed token accounting; only a verified training run manifest can report tokens actually processed during training. The tokenizer is loaded with `local_files_only=True`, so this command never silently downloads weights or tokenizer assets.


## Included synthetic seed data

The repository includes `data/seed/` with 512 train, 64 validation, and 64 test examples in Arabic and English. These original CC0-1.0 examples cover arithmetic, Boolean logic (AND/OR/XOR), string transformations, and simple Python output. They are a small pipeline/bootstrap dataset, not a general pretraining corpus. Validate the three files and build the rights-gated catalog before using them. Keep validation and test out of optimizer training.

Regenerate the committed deterministic seed files with `python scripts/generate_seed_corpus.py`.
