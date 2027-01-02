<div align="center">

<img src="assets/branding/highnode-mark.svg" alt="HighNode network emblem" width="132"/>

# HighNode

### Independent AI Ecosystem · HighNode n-1 · Developer Studio

**One intelligence platform. Two experiences. Local-first by design.**

[![Project](https://img.shields.io/badge/PROJECT-HighNode-2563EB?style=for-the-badge&labelColor=091426)](https://github.com/youssefali-sudo/HighNode)
[![Stage](https://img.shields.io/badge/STAGE-ACTIVE%20RESEARCH-64748B?style=for-the-badge&labelColor=091426)](#current-status)
[![License](https://img.shields.io/badge/SOURCE-GPL--3.0-CBD5E1?style=for-the-badge&labelColor=091426)](LICENSE)
[![Python](https://img.shields.io/badge/PYTHON-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Android](https://img.shields.io/badge/ANDROID-CLIENT-3DDC84?style=flat-square&logo=android&logoColor=white)](android/)
[![Windows](https://img.shields.io/badge/WINDOWS-CLIENT-0078D4?style=flat-square&logo=windows&logoColor=white)](desktop/)

[API Quickstart](docs/API_QUICKSTART.md) · [SDK guide](sdk/README.md) · [Website](index.html) · [Brand Identity](docs/BRAND_IDENTITY.md) · [Architecture](docs/PRODUCT_ARCHITECTURE.md) · [Roadmap](ROADMAP.md) · [Model Research](training/HIGHNODE_N1_MASTER_PLAN.md) · [Security](docs/SESU444_SECURITY_SPEC.md) · [Knowledge Engine](docs/SUSU666_SPEC.md) · [Issues](https://github.com/youssefali-sudo/HighNode/issues)

</div>

---

## What is HighNode?

**HighNode** is an independent AI ecosystem being developed around a shared intelligence core. It has two product experiences:

- **HighNode Assistant** — an everyday AI experience for conversation, learning, writing, research, and working with files.
- **HighNode Developer Studio** — a developer-focused workspace for repository context, code exploration, debugging workflows, and engineering tools.

Both experiences are designed to share the same hybrid architecture, with local capabilities and optional online inference under explicit user control.

## Meet the first model program: HighNode n-1

**HighNode n-1** is the first named model research program in the HighNode ecosystem. The goal is to develop an Arabic-first, multilingual model with strong reasoning, mathematics, science, and coding capabilities.

This is a research objective, not a claim that the model currently matches or exceeds leading commercial models. Any capability or performance claim must be supported by reproducible evaluation.

## HighNode n-1: 1B development track

The first 1B-class candidate architecture is now specified in [highnode-1b-dense.json](configs/model/highnode-1b-dense.json), with a staged training and validation plan in [1B_STAGED_TRAINING_PLAN.md](training/1B_STAGED_TRAINING_PLAN.md). This is an architecture milestone only: **there are no trained 1B weights yet**. The next gates are tokenizer/data validation, tiny and intermediate-scale parity tests, and a measured multi-GPU training preflight. A configuration file is not a model checkpoint.

## Polyglot development

The repository includes shared chat-request validators in **Python, C++17, Rust, Go, TypeScript/JavaScript, Java 17, C#/.NET 8, Ruby, and Swift**. Python, Go, and TypeScript also provide minimal OpenAI-compatible HTTP clients; other SDK modules currently focus on request validation. See [SDK guide](sdk/README.md). See [SDK guide](sdk/README.md).

## Multilingual engineering

HighNode includes a Unicode-first text layer for canonical normalization, mixed-script profiling, bidirectional text hints, and extensible language tags. This is foundational internationalization support—not a claim of fluent model performance in every language. See [Multilingual Support](docs/MULTILINGUAL_SUPPORT.md) for current coverage and the data, tokenizer, and evaluation roadmap.

## Core technology

| Component | Purpose | Current implementation |
|---|---|---|
| **SUSU666** | Knowledge and retrieval subsystem | Local SQLite/FTS5 indexing and BM25 search, with supported document readers |
| **SESU444** | Security subsystem | AES-256-GCM encryption envelopes, Argon2id key derivation helpers, and Ed25519 manifest signatures |
| **Hybrid Router** | Local/online inference routing | Local / Online / Auto selection and separate consent controls in client interfaces |
| **Developer Workspace** | Repository-aware tools | Bounded, read-only indexing, file browsing, and code search |
| **Model Research** | Tokenizer, training, and evaluation | Small-scale experiments, configuration tooling, and benchmark utilities |

These are implementation components at different maturity levels. Their presence does not mean every planned platform feature is complete or independently security-audited.

## Apps and deployment

<div align="center">

| Android | Windows | Self-hosted API |
|:---:|:---:|:---:|
| Native client | Portable desktop client | Docker deployment |
| [Build workflow](https://github.com/youssefali-sudo/HighNode/actions/workflows/android-apk.yml) | [Build workflow](https://github.com/youssefali-sudo/HighNode/actions/workflows/windows-desktop.yml) | [Deployment guide](docs/CLOUD_DEPLOYMENT.md) |

</div>

**Important:** Android and Windows clients do not bundle model weights. They connect to a separately hosted HighNode inference API. There is currently no public production inference endpoint supplied by this repository. Build artifacts are development/test builds unless explicitly marked and signed as releases.

### Get started with the HighNode API

See the [API Quickstart](docs/API_QUICKSTART.md) for API-key generation, authenticated requests, Python/JavaScript examples, and the interactive OpenAPI docs served at `/docs`. The repository does not currently provide a shared public API endpoint or hosted key-issuance portal; each deployment operator configures and distributes keys securely.

### Run the API with Docker

Requirements: Docker Engine with the Compose plugin, a compatible checkpoint, and a private API key.

```bash
export HighNode_AI_API_KEY='replace-with-a-long-random-secret'
export HighNode_AI_CHECKPOINT_HOST_PATH='/absolute/path/to/checkpoint'
export HighNode_AI_DEVICE='auto'

docker compose up --build -d
docker compose logs -f highnode-api
```

The API binds to localhost by default at `127.0.0.1:8000`. For remote access, put it behind HTTPS and an authenticated gateway. Never expose an unauthenticated inference port directly to the public internet.

See [Cloud Deployment](docs/CLOUD_DEPLOYMENT.md) for configuration details.

## Current status

HighNode is in active research and engineering development.

- A small model experiment of approximately **3.08 million parameters** was trained from random initialization on a limited synthetic bilingual dataset. It is a pipeline baseline, not a capable general-purpose assistant.
- The **10B-class configuration is an architecture blueprint only**; it is not a trained checkpoint.
- HighNode n-1 is a model research program. It has not yet been released as a frontier-scale trained model.
- The Android and Windows clients are API clients; neither currently includes standalone offline model weights.
- A successful build validates a build pipeline, not model quality, security, or production readiness.

| Area | Status |
|---|---|
| HighNode brand and product architecture | Defined |
| HighNode Assistant / Developer Studio | Product experiences under active development |
| SUSU666 retrieval | Initial local implementation |
| SESU444 security helpers | Initial implementation; independent audit and platform keystore integration remain |
| Android / Windows clients | Buildable client applications; require configured API |
| Docker inference API | Self-hosting path; requires compatible checkpoint and configuration |
| HighNode n-1 | Research program; no frontier-scale release |
| Public hosted inference service | Not provided |

## Local-first principles

HighNode is designed to move core chat, knowledge retrieval, and data protection toward on-device operation without requiring a mandatory HighNode-operated server.

The local-first roadmap is a target architecture, not a claim that all current clients already perform inference fully offline. Read [Local-First Architecture](docs/LOCAL_FIRST_ARCHITECTURE.md).

Our engineering principles:

1. Keep user data local by default wherever the feature supports it.
2. Make remote inference and remote knowledge sharing explicit choices.
3. Never execute model-generated commands directly on the host.
4. Review dataset provenance, licensing, and quality before training.
5. Publish evaluation scope, limitations, and reproducible results with model releases.
6. Do not claim model superiority without independent evidence.

## Repository structure

```text
HighNode/
├── android/               Android client
├── desktop/               Windows desktop client
├── api/                   Authenticated inference API
├── inference/             Checkpoint inference runtime
├── HighNode core/               Legacy-compatible Python package
├── model/ tokenizer/      Model and tokenizer research
├── training/ data/        Training experiments and data pipeline
├── evaluation/            Evaluation and comparison tools
├── docs/                  Architecture and subsystem specifications
├── sdk/                   Multi-language protocol SDKs and HTTP clients
├── assets/branding/       HighNode visual identity
├── configs/               Runtime and model configurations
├── scripts/               Engineering and research utilities
└── tests/                 Unit and contract tests
```

The `HighNode core` Python import package and `HighNode_AI_*` environment variables are retained for compatibility with existing code and deployments. They are internal legacy identifiers, not the current product name.

## Development

Python 3.11+:

```bash
python -m pip install -e ".[dev,security,knowledge]"
python -m unittest discover -s tests -v
python -m compileall -q api inference HighNode core web_research
```

Install training dependencies only in an environment with suitable compute:

```bash
python -m pip install -e ".[training]"
```

## Contributing and support

- **Source code:** [github.com/youssefali-sudo/HighNode](https://github.com/youssefali-sudo/HighNode)
- **Bug reports and feature requests:** [GitHub Issues](https://github.com/youssefali-sudo/HighNode/issues)
- **Development discussion:** [Pull Requests](https://github.com/youssefali-sudo/HighNode/pulls)
- **Founder / developer:** [Youssef Ali Mahmoud](https://github.com/youssefali-sudo)

Please include reproducible steps, environment details, and relevant logs when reporting a bug. Never include API keys, passwords, private datasets, or personal information in an issue.

## License

Source code is licensed under **GPL-3.0-or-later**. Model weights, datasets, and other artifacts may have separate terms; check the relevant artifact documentation before use.

<div align="center">

**HighNode — Intelligence, engineered independently.**

*HighNode n-1 · SUSU666 · SESU444*

</div>
