<div align="center">

<img src="assets/branding/supy-ai-mark.svg" alt="SUPY AI" width="132"/>

# SUPY AI

### Independent Language Model · Intelligence Engine · Arabic-First

[![Project](https://img.shields.io/badge/PROJECT-INDEPENDENT%20LLM-00F5A0?style=for-the-badge&labelColor=090A0F)](https://github.com/youssefali-sudo/SUPY-AI)
[![Stage](https://img.shields.io/badge/STAGE-FOUNDATION-7B2CBF?style=for-the-badge&labelColor=090A0F)](#project-status)
[![License](https://img.shields.io/badge/CODE-GPL--3.0-00D9F5?style=for-the-badge&labelColor=090A0F)](LICENSE)
[![CI](https://github.com/youssefali-sudo/SUPY-AI/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/youssefali-sudo/SUPY-AI/actions/workflows/ci.yml)
[![Security](https://github.com/youssefali-sudo/SUPY-AI/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/youssefali-sudo/SUPY-AI/actions/workflows/security.yml)

**SUPY AI is being engineered as an independently trainable and deployable language-model project.**

[Architecture](docs/ARCHITECTURE.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

</div>

---

## The mission

Build a SUPY-owned language model with its own tokenizer, training data pipeline, model checkpoints, evaluation process and inference runtime. Arabic (including Egyptian Arabic), English, programming and structured task output are first-class goals.

SUPY AI is a standalone project. Integration with SUPY OS is optional and isolated behind a future bridge contract.

## Project status

> **Honest status (2026-12-28):** SUPY has completed a reproducible **2.96M-parameter research experiment trained from random initialization** on generated bilingual arithmetic data. Its held-out exact-match score is **25.83% (31/120)**. This is evidence that the training pipeline can produce and evaluate a checkpoint—not evidence of a useful general assistant. The checkpoint is a 30-day GitHub Actions artifact, not committed to Git. No 1.5B–3B model or production-ready assistant exists yet. See [the experiment report](training/EXPERIMENTS.md).

| Capability | Current state |
|---|---|
| Independent project/repository | Foundation initialized |
| Model architecture | Configurable decoder-only Transformer; parameter estimator and shape checks |
| Dataset pipeline | JSONL validation, explicit license allow-list, exact deduplication, deterministic splits and provenance manifest |
| Tokenizer | Byte-level BPE trainer, role chat template, corpus hash manifest and quality evaluation utility |
| Training | Local training entry point; requires prepared data and compute |
| Inference | Local-checkpoint-only runtime; no automatic model downloads |
| Evaluation | Local checkpoint harness with exact-match, latency and category reports |
| API | Optional FastAPI service with bearer-key authentication required for generation |
| Quantization / GGUF / ONNX | Planned; conversion and parity validation not yet implemented |
| SUPY OS bridge | Optional contract only; no privileged OS actions |
| Trained SUPY weights | 2.96M narrow-domain research checkpoint; not a general assistant |

## Product vision — DeepSeek-level ambition, SUPY-owned technology

SUPY AI aims to deliver a capable assistant experience in the same broad category as modern systems such as DeepSeek: useful multi-turn chat, strong Arabic and English understanding, programming assistance, structured outputs, reasoning-oriented tasks and efficient inference.

**This is a product and engineering target, not a claim of current parity.** SUPY AI will build and validate its own tokenizer, training corpus, model weights, post-training process and runtime. It will not copy another project's branding or claim another model's benchmark results.

### Target capabilities

| Area | SUPY AI target |
|---|---|
| Conversation | Multi-turn assistant with context management |
| Arabic | Modern Standard Arabic and Egyptian Arabic |
| Multilingual | Arabic and English, with a documented path to more languages |
| Coding | Explain, generate, review and debug code |
| Reasoning | Stepwise task solving, math and structured problem workflows |
| Output control | Reliable JSON / schema-constrained output |
| Tool use | Permissioned tools behind an explicit policy layer; never arbitrary host execution |
| Efficiency | Measured memory, latency and throughput; quantization after quality checks |
| Deployment | Local inference first, then independently operated server/web deployment |
| Trust | Dataset provenance, safety evaluation, reproducible releases and model cards |

### What remains before a real model release

1. **Data foundation:** curate and document legally usable Arabic, Egyptian Arabic, English, code and reasoning datasets; remove duplicates and validate quality.
2. **Tokenizer milestone:** train SUPY's tokenizer, publish its vocabulary/configuration and test Arabic segmentation and code handling.
3. **First working model:** run a tiny end-to-end training experiment to prove data loading, loss reduction, checkpoint saving and local inference.
4. **Pretraining:** scale toward the planned 1.5B–3B research target only when data, compute and reproducibility are ready.
5. **Post-training:** instruction tuning, conversation formatting, tool-use boundaries and safety tuning.
6. **Evaluation:** publish Arabic/English, coding, reasoning, hallucination, safety, latency and memory results against clearly named baselines.
7. **Deployment:** optimize inference, add quantization and format conversions, verify output parity, and package standalone serving.
8. **SUPY OS integration:** optional authenticated broker integration; separate from the standalone model release.

A DeepSeek-like level of usefulness is a long-term objective. Completion is measured by released artifacts and reproducible benchmark evidence—not by the number of repository files or a percentage guessed in advance.

## Architecture

```text
SUPY AI
├── data/                 JSONL schema, validation and dataset preparation
├── tokenizer/            SUPY tokenizer training and metadata
├── model/                Decoder-only Transformer configuration and model
├── training/             Reproducible local training entry point
├── inference/            Local checkpoint loading and generation
├── api/                  Optional HTTP API
├── ui/                   Cyber-Core web interface
├── integration/supy-os/  Optional, non-privileged bridge contract
├── evaluation/           Quality, safety and performance evaluation
├── configs/              Model, tokenizer and runtime configurations
└── tests/                Offline unit and contract tests
```

See [the full architecture](docs/ARCHITECTURE.md), [dataset governance guide](data/README.md) and [model card](MODEL_CARD.md).

## Quick start

Python 3.11+ is recommended. The dependency-light checks need no model weights:

\`\`\`bash
python -m pip install -e ".[dev]"
python -m unittest discover -s tests -v
python scripts/validate_dataset.py --input data/examples/sample.jsonl
python scripts/prepare_dataset.py --input data/examples/sample.jsonl --output-dir build/sample-dataset --approved-license CC0-1.0
python scripts/inspect_model_config.py --config configs/model/supy-base.json --min-parameters 1500000000 --max-parameters 3000000000
\`\`\`

Install the optional ML stack on a machine with a compatible PyTorch build:

\`\`\`bash
python -m pip install -e ".[training]"
\`\`\`

Train and evaluate a tokenizer only after preparing a representative, approved
local corpus. Evaluate a model only after a local checkpoint exists:

\`\`\`bash
python tokenizer/train_tokenizer.py --input corpus/approved.txt --output artifacts/tokenizer
python scripts/evaluate_tokenizer.py --tokenizer artifacts/tokenizer --input corpus/arabic-review.txt --output reports/tokenizer.json
python scripts/evaluate_local.py --checkpoint artifacts/supy-checkpoint --input evaluation/my-cases.jsonl --output reports/model.json
\`\`\`

The model runtime accepts **local checkpoint paths only**. It does not fetch
weights from a third-party provider or model hub. See
[docs/GETTING_STARTED.md](docs/GETTING_STARTED.md).

## Model direction

- Decoder-only Transformer, configurable target range of 1.5B–3B parameters.
- Arabic-first multilingual tokenizer and data mixture.
- Native structured-output training examples, including JSON.
- Quantization is an optimization target, not a promise of zero latency.
- Latency, memory, quality and safety must be measured on declared hardware.

## Cyber-Core identity

| Token | Value | Meaning |
|---|---|---|
| Obsidian Void | `#090A0F` | Primary background |
| Cyber Emerald | `#00F5A0` | Primary signal |
| Electric Violet | `#7B2CBF` | Deep processing |
| Hyper Cyan | `#00D9F5` | Active interaction |
| Plasma Crimson | `#FF2A6D` | Warning / safety |

## Non-negotiable engineering rules

1. No claim of model sovereignty without SUPY-owned weights and provenance records.
2. No hidden remote model fallback or external inference dependency.
3. No dataset enters training without schema, license and quality review.
4. No model-generated command executes directly on the host or SUPY OS.
5. OS integration must pass through a separately authenticated and authorized platform broker.
6. Keep model, tokenizer, dataset and code licenses explicit and separate.
7. Every release must publish evaluation scope, limitations and reproducibility metadata.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). The project welcomes dataset engineering, Arabic evaluation, tokenizer research, model optimization, inference and UI contributions.

---

<div align="center">

**SUPY AI — Intelligence, engineered independently.**

Built under the SUPY project · [Repository](https://github.com/youssefali-sudo/SUPY-AI)

</div>


## Polyglot engineering stack

The project is expanding beyond Python with independently tested components:

| Language | Responsibility | Status |
|---|---|---|
| Python | Data governance, tokenizer research, training orchestration, evaluation | Active |
| C++17 | Deterministic CPU sampling reference and future optimized inference kernels | Initial reference implementation |
| Rust | Untrusted-intent policy gate for future broker integration | Initial policy crate |
| CUDA C++ | Future GPU kernels after correctness baselines and suitable CI hardware | Planned |
| TypeScript | Future web client and typed streaming protocol | Planned |
| CMake / Cargo | Native build and Rust test orchestration | Active |

The C++ sampler is a reference contract, not a full Transformer inference engine.
The Rust crate is not an OS authorization system; a trusted host broker must
still authenticate users, enforce capabilities and collect consent. No model
weights are included and no training is claimed by these language additions.
