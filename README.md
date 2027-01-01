<div align="center">

<img src="assets/branding/supy-ai-mark.svg" alt="HighNode Arabian Horse Emblem" width="132"/>

# HighNode

### Independent Intelligence · Native Apps · Self-hosted Engine

**Built independently. Growing deliberately.**

[![Project](https://img.shields.io/badge/PROJECT-INDEPENDENT%20LLM-2563EB?style=for-the-badge&labelColor=091426)](https://github.com/youssefali-sudo/SUPY-AI)
[![Stage](https://img.shields.io/badge/STAGE-RESEARCH-64748B?style=for-the-badge&labelColor=091426)](#project-status)
[![License](https://img.shields.io/badge/CODE-GPL--3.0-CBD5E1?style=for-the-badge&labelColor=091426)](LICENSE)

[**Open animated announcement page**](index.html) · [Brand identity](docs/BRAND_IDENTITY.md) · [Product architecture](docs/PRODUCT_ARCHITECTURE.md) · [Download & build notes](ANNOUNCEMENT.md) · [Architecture](docs/ARCHITECTURE.md) · [Local-first migration](docs/LOCAL_FIRST_ARCHITECTURE.md) · [SUSU666 retrieval spec](docs/SUSU666_SPEC.md) · [SESU444 security spec](docs/SESU444_SECURITY_SPEC.md) · [Hugging Face model card](huggingface/README.md) · [Roadmap](ROADMAP.md) · [Report an issue](https://github.com/youssefali-sudo/SUPY-AI/issues)

</div>

---

## HighNode — one core, three ways to run it

An open-source AI ecosystem with two experiences: an everyday assistant across web and native apps, and a dedicated Developer Studio. Both share a hybrid local/online intelligence core, SUSU666 universal retrieval, and SESU444 local security.

| <img src="https://img.shields.io/badge/ANDROID-APK-2563EB?style=flat-square" alt="Android"/> | <img src="https://img.shields.io/badge/WINDOWS-DESKTOP-64748B?style=flat-square" alt="Windows"/> | <img src="https://img.shields.io/badge/DOCKER-ENGINE-0EA5E9?style=flat-square" alt="Docker"/> |
|---|---|---|
| Native Android client | Portable Windows x64 client | Self-hosted inference API |
| [Open latest APK build](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52253300227) | [Open latest Windows build](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52252908394) | [Deployment guide](docs/CLOUD_DEPLOYMENT.md) |

<sub>Android and Windows links open GitHub Actions. Download the artifact from the run page. These are debug/test builds, not signed store releases.</sub>

## One ecosystem, two experiences

- **Everyday assistant:** accessible web and native apps for chat, files, voice, learning, writing, and research.
- **Developer Studio:** code-aware workspaces, repository context, debugging, testing, SDK/API tools, and permission-scoped integrations.

Both share the same hybrid intelligence core. Read [Product Architecture](docs/PRODUCT_ARCHITECTURE.md).

## Implemented local subsystems

- **SUSU666 initial runtime:** local SQLite/FTS5 indexing and BM25 search for extracted text, with initial TXT/Markdown/HTML/DOCX readers and optional PDF support. See [Knowledge API](docs/LOCAL_KNOWLEDGE_API.md).
- **SESU444 initial helpers:** AES-256-GCM + Argon2id encryption envelopes and Ed25519 manifest signatures. Platform keystore integration and independent review are still pending.
- **Hybrid router:** local-first routing plus an OpenAI-compatible online adapter. Per-request Local / Online / Auto selection and separate remote-chat / knowledge consent are available in the web, Android, and Windows clients. See [Hybrid Routing](docs/HYBRID_ROUTING.md).
- **Developer workspace preview:** web UI plus authenticated endpoints for bounded, read-only repository indexing, file browsing and code search; excludes common secrets/dependency folders and never executes source code. See [Developer Workspace](docs/DEVELOPER_WORKSPACE.md) and open [`developer.html`](developer.html).

## Local-first direction

The target product is designed to run core chat, knowledge retrieval, and local data protection on the user's device without a mandatory HighNode-operated server. This is a migration target, not a feature claim for the current builds: Android and Windows clients still call a separate HighNode API today. See [Local-First Architecture](docs/LOCAL_FIRST_ARCHITECTURE.md), [SUSU666](docs/SUSU666_SPEC.md), and [SESU444](docs/SESU444_SECURITY_SPEC.md).

## HighNode n-1 — next-generation model program

HighNode n-1 is the research program for a much stronger Arabic-first general model across reasoning, mathematics, science, coding, and multilingual tasks. Its goal is to compete with leading models, but no superiority claim is made until independent, reproducible benchmarks support it. Read the [HighNode n-1 master plan](training/SUPY_1_MASTER_PLAN.md).

## Project status

HighNode is a research-stage independent model project. The repository includes a native Android client, a Windows desktop client, a Dockerized inference API, tokenizer/training experiments and evaluation tooling.

A 3.08M-parameter model was trained from random initialization on a small synthetic bilingual dataset. Its measured results are a narrow pipeline baseline, not evidence of a capable general assistant. The 10.093B configuration is an architecture blueprint only; it is not trained. No production inference server or generally capable checkpoint is currently provided.

| Component | Status |
|---|---|
| HighNode model and tokenizer research | Active; small synthetic experiments only |
| Android APK | Debug build succeeded; connects to a separately hosted HighNode engine |
| Windows desktop | Portable unsigned x64 build succeeded; connects to HighNode engine |
| Docker inference | Container build workflow; requires compatible local checkpoint |
| Public hosted engine | Not provisioned |
| Trained 10B model | Not available; architecture blueprint only |
| Browser chat app | Removed; native clients remain the product focus |
| Announcement website | Static promotional landing page only; no browser chat or inference UI |

## Important before installing

- The Android and Windows clients do **not** bundle model weights.
- Both clients require a separately hosted HighNode engine endpoint.
- No public production inference server is currently available.
- Docker is the self-hosting option; it requires a compatible HighNode checkpoint and a secret API key.
- Current model experiments are research baselines, not a general-purpose assistant.
- No external commercial model API is used as an inference fallback.

## Install and run

### Android APK

1. Open the [latest Android Actions run](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52253300227).
2. Find **Artifacts** and download `supy-ai-android-debug`.
3. Extract the archive and install the APK on a compatible Android device.
4. Configure the client with an available HighNode engine endpoint.

See [Android build guide](android/README.md).

### Windows desktop

1. Open the [latest Windows Actions run](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52252908394).
2. Download `supy-ai-windows-x64` from **Artifacts**.
3. Extract and run the portable executable.
4. Configure the client with an available HighNode engine endpoint.

See [Windows desktop guide](desktop/README.md). The executable is currently unsigned.

### Docker inference engine

Requirements: Docker Engine with Compose plugin, a compatible HighNode checkpoint, and a secret API key.

1. Prepare a host directory containing a compatible checkpoint.
2. Set the required environment variables in your shell or a protected environment file.
3. Start the service:

```bash
export SUPY_AI_API_KEY='replace-with-a-long-random-secret'
export SUPY_AI_CHECKPOINT_HOST_PATH='/absolute/path/to/supy-checkpoint'
export SUPY_AI_DEVICE='auto'
docker compose up --build -d
docker compose logs -f supy-api
```

The API is bound to localhost by default at `127.0.0.1:8000`. For remote access, put it behind HTTPS and an authenticated gateway; do not expose an unauthenticated port directly to the internet. See [cloud deployment](docs/CLOUD_DEPLOYMENT.md).

For NVIDIA GPU use, install the NVIDIA Container Toolkit and pass GPU access to Docker according to the host's Docker configuration. CPU inference can be selected with `SUPY_AI_DEVICE=cpu`; `auto` chooses an available supported device.

## Announcement & contact

- **Downloads and build notices:** [ANNOUNCEMENT.md](ANNOUNCEMENT.md)
- **Source repository:** [github.com/youssefali-sudo/SUPY-AI](https://github.com/youssefali-sudo/SUPY-AI)
- **Developer profile:** [github.com/youssefali-sudo](https://github.com/youssefali-sudo)
- **Support / bug reports / feature requests:** [GitHub Issues](https://github.com/youssefali-sudo/SUPY-AI/issues)

Only verified project links are listed here. Social accounts and a public support email can be added when their exact URLs/addresses are provided.

## Development checks

Python 3.11+:

```bash
python -m pip install -e ".[dev,security,knowledge]"
python -m unittest discover -s tests -v
python -m compileall -q api inference supy_ai web_research
```

Training dependencies are optional and should be installed only on a suitable machine:

```bash
python -m pip install -e ".[training]"
```

## Repository map

```text
SUPY-AI/
├── android/              Native Android application
├── desktop/              Windows desktop client
├── api/                  Authenticated SUPY inference API
├── inference/            Local checkpoint runtime
├── supy_ai/              Model, SUSU666, SESU444 and Developer workspace
├── model/ tokenizer/     Model and tokenizer research
├── training/ data/       Training experiments and dataset pipeline
├── evaluation/           Model evaluation utilities
├── assets/branding/      Official HighNode visual identity
├── Dockerfile            Inference container
├── docker-compose.yml    Self-hosted deployment
└── tests/                Offline unit and contract tests
```

## Engineering rules

1. No external model-provider fallback.
2. No claim of model sovereignty without HighNode-owned weights and provenance.
3. No model-generated command executes directly on the host or operating system.
4. No dataset enters training without schema, license and quality review.
5. Every model release must publish evaluation scope and limitations.
6. A successful build is not proof of model quality or production readiness.

## License

Source code: GPL-3.0-or-later. Dataset and model artifact terms are documented separately.

<div align="center">

**HighNode — Intelligence, engineered independently.**

</div>
