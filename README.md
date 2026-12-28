<div align="center">

<img src="assets/branding/supy-ai-mark.svg" alt="SUPY AI" width="132"/>

# SUPY AI

### Independent Language Model · Intelligence Engine · Arabic-First

[![Project](https://img.shields.io/badge/PROJECT-INDEPENDENT%20LLM-00F5A0?style=for-the-badge&labelColor=090A0F)](https://github.com/youssefali-sudo/SUPY-AI)
[![Stage](https://img.shields.io/badge/STAGE-RESEARCH-7B2CBF?style=for-the-badge&labelColor=090A0F)](#project-status)
[![License](https://img.shields.io/badge/CODE-GPL--3.0-00D9F5?style=for-the-badge&labelColor=090A0F)](LICENSE)
[![CI](https://github.com/youssefali-sudo/SUPY-AI/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/youssefali-sudo/SUPY-AI/actions/workflows/ci.yml)
[![Security](https://github.com/youssefali-sudo/SUPY-AI/actions/workflows/security.yml/badge.svg?branch=main)](https://github.com/youssefali-sudo/SUPY-AI/actions/workflows/security.yml)

**SUPY AI is an independently engineered language-model research project.**

[Architecture](docs/ARCHITECTURE.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Publication guide](docs/PUBLICATION_GUIDE.md) · [Release readiness](docs/RELEASE_READINESS.md)

</div>

---

## The mission

Build a SUPY-owned language model with its own tokenizer, training data pipeline, model checkpoints, evaluation process and inference runtime. Arabic (including Egyptian Arabic), English, programming and structured task output are first-class goals.

SUPY AI is a standalone project. Integration with SUPY OS is optional and isolated behind a future bridge contract.

## Project status

> **Publication status (2026-12-28):** The repository is being prepared for a versioned source/research preview. See [the publication guide](docs/PUBLICATION_GUIDE.md) and [release readiness](docs/RELEASE_READINESS.md). This is not a hosted assistant release or a trained 10B model.\n\n**Honest status (2026-12-28):** The repository has a working engineering foundation and reproducible CPU research-training workflows. A 3.08M-parameter model was trained from random initialization for five epochs on 1,636 generated bilingual multi-domain examples and evaluated on 210 held-out cases. It achieved 26 exact matches (12.38%). Category results are uneven and the Boolean test subset is very small, so this score is only a pipeline baseline—not evidence of useful general assistant capability. Earlier arithmetic experiments scored 25.83% (31/120) and 0% (0/120) with assistant-only loss. The checkpoint is a temporary GitHub Actions artifact, not a stable model release. There is no 1.5B–3B trained model, no validated general-purpose assistant, and no production inference service. See [the experiment log](training/EXPERIMENTS.md).

| Capability | Current state |
|---|---|
| Independent project/repository | Foundation initialized |
| Model architecture | Configurable decoder-only Transformer; 10.093B dense architecture blueprint added (not trained) |
| Dataset pipeline | JSONL validation, license allow-list, exact deduplication, deterministic splits, provenance, plus a 4-category bilingual synthetic research suite |
| Tokenizer | Byte-level BPE trainer, chat template, corpus hash manifest and quality evaluation utility |
| Training | Reproducible CPU workflows; 3.08M-parameter multi-domain synthetic experiment completed |
| Inference | Local-checkpoint-only runtime; no automatic model downloads |
| Evaluation | Local harness with exact-match, category and latency reports |
| API | Optional authenticated FastAPI service; explicit local-checkpoint or OpenAI-compatible external-provider mode; not hosted by default |
| UI | Static browser client; self-hosted testing interface, not a managed public service |
| Quantization / GGUF / ONNX | Planned; conversion and parity validation not implemented |
| SUPY OS bridge | Optional contract only; no privileged OS actions |
| Trained SUPY weights | 3.08M narrow-domain synthetic research artifact; 10B target is architecture-only, not trained |

## Product vision — independent, Arabic-first intelligence

SUPY AI aims to become a capable assistant in the broad category of modern language models: useful multi-turn chat, strong Arabic and English understanding, programming assistance, structured outputs, reasoning-oriented tasks and efficient inference.

**This is a long-term target, not a claim of current parity with DeepSeek, Claude or any other model.** SUPY AI will build and validate its own tokenizer, training corpus, model weights, post-training process and runtime.

### Target capabilities

| Area | SUPY AI target |
|---|---|
| Conversation | Multi-turn assistant with context management |
| Arabic | Modern Standard Arabic and Egyptian Arabic |
| Multilingual | Arabic and English, with a documented path to more languages |
| Coding | Explain, generate, review and debug code |
| Reasoning | Math and structured problem workflows |
| Output control | Reliable JSON / schema-constrained output |
| Tool use | Permissioned tools behind an explicit policy layer; never arbitrary host execution |
| Efficiency | Measured memory, latency and throughput; quantization after quality checks |
| Deployment | Local inference first, then independently operated server/web deployment |
| Trust | Dataset provenance, safety evaluation, reproducible releases and model cards |

### Gates before a model release

1. Curate and document legally usable Arabic, Egyptian Arabic, English, code and reasoning datasets.
2. Train and evaluate the SUPY tokenizer on representative, reviewed data.
3. Demonstrate stable loss reduction, checkpoint reload and local inference on a tiny model.
4. Scale pretraining only when data quality, compute and reproducibility are ready.
5. Complete instruction tuning, safety tuning and conversation-format validation.
6. Publish Arabic/English, coding, reasoning, factuality, safety, latency and memory evaluations.
7. Implement and test quantization/conversion parity before packaging.
8. Keep optional SUPY OS integration behind a separately authenticated broker.

A strong assistant is measured by reproducible evidence, not repository size or guessed completion percentages.

## Architecture

```text
SUPY AI
├── data/                 JSONL schema, validation and dataset preparation
├── tokenizer/            SUPY tokenizer training and metadata
├── model/                Decoder-only Transformer configuration and model
├── training/             Reproducible local training entry point
├── inference/            Local checkpoint loading and generation
├── api/                  Optional HTTP API
├── ui/                   Cyber-Core web interface\n├── android/              Native Android client for the remote SUPY engine
├── integration/supy-os/  Optional, non-privileged bridge contract
├── evaluation/           Quality, safety and performance evaluation
├── configs/              Model, tokenizer and runtime configurations
└── tests/                Offline unit and contract tests
```

See [Android client build and connection guide](android/README.md), [architecture](docs/ARCHITECTURE.md), [10B dense blueprint](docs/SUPY_10B_BLUEPRINT.md), [10B training gates](training/10B_TRAINING_PLAN.md), [dataset governance](data/README.md) and [model card](MODEL_CARD.md).

## Quick start

Python 3.11+ is recommended. Dependency-light checks need no model weights:

```bash
python -m pip install -e ".[dev]"
python -m unittest discover -s tests -v
python scripts/validate_dataset.py --input data/examples/sample.jsonl
python scripts/prepare_dataset.py --input data/examples/sample.jsonl --output-dir build/sample-dataset --approved-license CC0-1.0
python scripts/inspect_model_config.py --config configs/model/supy-base.json --min-parameters 1500000000 --max-parameters 3000000000
```

Install the optional ML stack on a compatible machine:

```bash
python -m pip install -e ".[training]"
```

Train a tokenizer only after preparing a representative, approved local corpus. Evaluate only an already available local checkpoint:

```bash
python tokenizer/train_tokenizer.py --input corpus/approved.txt --output artifacts/tokenizer
python scripts/evaluate_tokenizer.py --tokenizer artifacts/tokenizer --input corpus/arabic-review.txt --output reports/tokenizer.json
python scripts/evaluate_local.py --checkpoint artifacts/supy-checkpoint --input evaluation/my-cases.jsonl --output reports/model.json
```

The SUPY-owned model runtime accepts local checkpoint paths only and never fetches model weights from a third-party hub. Separately, the optional API can be explicitly configured to route chat requests to an operator-supplied OpenAI-compatible endpoint while SUPY weights continue training; this is a temporary serving bridge, not SUPY-owned inference. See [getting started](docs/GETTING_STARTED.md) and [cloud deployment](docs/CLOUD_DEPLOYMENT.md).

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
8. A successful CI run is not proof of model quality or production security.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Contributions are welcome in dataset engineering, Arabic evaluation, tokenizer research, model optimization, inference and UI.

---

<div align="center">

**SUPY AI — Intelligence, engineered independently.**

Built under the SUPY project · [Repository](https://github.com/youssefali-sudo/SUPY-AI)

</div>

## Polyglot engineering stack

| Language | Responsibility | Status |
|---|---|---|
| Python | Data governance, tokenizer research, training orchestration, evaluation | Active |
| C++17 | Deterministic CPU sampling reference and future optimized inference kernels | Initial reference implementation |
| Rust | Untrusted-intent policy gate for future broker integration | Initial policy crate |
| CUDA C++ | Future GPU kernels after correctness baselines and suitable CI hardware | Planned |
| TypeScript | Future web client and typed streaming protocol | Planned |
| CMake / Cargo | Native build and Rust test orchestration | Active |

The C++ sampler is a reference contract, not a full Transformer inference engine. The Rust crate is not an OS authorization system; a trusted host broker must still authenticate users, enforce capabilities and collect consent.


## Optional web research

Install the optional search extra with `pip install -e '.[api,web]'`. Set `SUPY_AI_API_KEY` as usual, start the API, then enable **بحث الإنترنت** in the chat UI. `POST /v1/research` provides bounded HTTPS search results; `POST /v1/chat/completions` accepts `web_search: true` and returns a `sources` array alongside the model response. Search excerpts are untrusted evidence, not instructions or training data. The optional provider currently returns search-engine result snippets; it does not crawl arbitrary pages or automatically train model weights.


Page enrichment attempts to extract readable text from up to three search-result pages. It accepts HTTPS HTML/XHTML only, disables redirects, checks DNS answers for public addresses, caps responses at 1 MB, and uses short timeouts. Extraction is best-effort and does not execute JavaScript. Extracted text is untrusted evidence, not training data or instructions.


### Expanded synthetic training data

The generator covers bilingual exact-answer arithmetic (addition, subtraction, multiplication, integer division, modulo, comparisons, and small powers), Boolean logic, string transforms, and Python print-expression outputs. These CC0 synthetic tasks are pipeline/debugging material only; they are not a substitute for licensed natural-language pretraining data. The former 1.8B configuration remains an untrained research specification. A separate 10.093B dense blueprint is now documented in [SUPY_10B_BLUEPRINT.md](docs/SUPY_10B_BLUEPRINT.md); it is architecture-only, not a trained checkpoint.


## Cloud inference preparation

The repository now includes a Dockerized inference service with checkpoint auto-loading, GPU device selection, a readiness endpoint, and a private-volume deployment template. See [Cloud deployment and training preparation](docs/CLOUD_DEPLOYMENT.md). This is deployment source code only: no GPU host or cloud billing has been provisioned, no model weights are included, and distributed 10B training is still a separate engineering milestone.


## Distributed training (experimental)

Single-node multi-GPU torchrun/FSDP scaffolding and resumable checkpoints are documented in [Cloud deployment and training preparation](docs/CLOUD_DEPLOYMENT.md). This is not yet a distributed 10B training implementation.


## Ollama local inference bridge

The authenticated SUPY API can route chat requests to an Ollama server that exposes its OpenAI-compatible API. Configure the SUPY API process (not the browser) with:

```bash
SUPY_AI_PROVIDER=external
SUPY_AI_EXTERNAL_BASE_URL=http://127.0.0.1:11434/v1
SUPY_AI_EXTERNAL_MODEL=<your-installed-ollama-model>
# SUPY_AI_EXTERNAL_API_KEY is not required for loopback-only Ollama
```

Keep `SUPY_AI_API_KEY` configured separately for clients calling SUPY. A loopback Ollama URL works only when Ollama and the SUPY API run on the same machine/network namespace. A remotely hosted SUPY API cannot reach a user's `127.0.0.1`; use a private, authenticated network endpoint over HTTPS instead. Never expose Ollama's unauthenticated port directly to the public internet. This bridge does not download models or provision an Ollama server.


## OpenAI inference bridge

For an operator-managed OpenAI API deployment, configure the SUPY API server (not the browser) with `SUPY_AI_PROVIDER=openai`, `OPENAI_API_KEY`, and `OPENAI_MODEL`. Keep the key in the hosting platform's server-side secret settings. This mode is inference-only: do not add OpenAI outputs to SUPY training datasets or use them to train SUPY weights. Applications serving minors require parent/guardian consent and age-appropriate safeguards; see OpenAI's current under-18 API guidance.
