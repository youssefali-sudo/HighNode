<div align="center">

<img src="assets/branding/supy-ai-mark.svg" alt="SUPY AI" width="124"/>

# SUPY AI

### Independent Language Model · Native Apps · Arabic-First

[![Project](https://img.shields.io/badge/PROJECT-INDEPENDENT%20LLM-00F5A0?style=for-the-badge&labelColor=090A0F)](https://github.com/youssefali-sudo/SUPY-AI)
[![Stage](https://img.shields.io/badge/STAGE-RESEARCH-7B2CBF?style=for-the-badge&labelColor=090A0F)](#project-status)
[![License](https://img.shields.io/badge/CODE-GPL--3.0-00D9F5?style=for-the-badge&labelColor=090A0F)](LICENSE)

**SUPY AI is an independently engineered language-model project. The supported client targets are Android, Windows and Docker-hosted inference.**

[Architecture](docs/ARCHITECTURE.md) · [Roadmap](ROADMAP.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

</div>

---

## Project status

SUPY AI is a research-stage independent model project. The repository includes a native Android client, a Windows desktop client, a Dockerized inference API, tokenizer/training experiments and evaluation tooling.

A 3.08M-parameter model was trained from random initialization on a small synthetic bilingual dataset. Its measured results are a narrow pipeline baseline, not evidence of a capable general assistant. The 10.093B configuration is an architecture blueprint only; it is not trained. No production inference server or generally capable checkpoint is currently provided.

| Component | Status |
|---|---|
| SUPY model and tokenizer research | Active; small synthetic experiments only |
| Android APK | Debug APK build workflow; connects to a separately hosted SUPY engine |
| Windows desktop | Portable unsigned x64 executable workflow; connects to SUPY engine |
| Docker inference | Container and Compose configuration; requires compatible local checkpoint |
| Public hosted engine | Not provisioned |
| Trained 10B model | Not available; architecture blueprint only |
| Browser UI / web app | Removed; native clients are the product focus |

## Product direction

- **Android:** native mobile client for the SUPY engine.
- **Windows:** native desktop client for the same first-party engine API.
- **Docker:** self-hosted inference API running only SUPY-owned local checkpoints.
- **Core model:** independent tokenizer, data preparation, training, evaluation and inference runtime.

No external commercial model API is used as a fallback. The clients do not bundle model weights. They connect to an operator-managed SUPY engine; until a compatible trained checkpoint and server are available, chat inference cannot produce useful answers.

## Build the clients

### Android APK

See [Android build guide](android/README.md). GitHub Actions builds an installable debug APK and publishes it as an artifact. It is not a Play Store-signed release.

### Windows

See [Windows desktop guide](desktop/README.md). GitHub Actions builds a portable x64 `SUPY-AI.exe`. It is currently unsigned.

### Docker engine

Requirements: Docker Engine with Compose plugin, a compatible SUPY checkpoint, and a secret API key.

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

## Development checks

Python 3.11+:

```bash
python -m pip install -e ".[dev]"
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
├── supy_ai/              Model implementation and configuration
├── model/ tokenizer/     Model and tokenizer research
├── training/ data/       Training experiments and dataset pipeline
├── evaluation/           Model evaluation utilities
├── Dockerfile            Inference container
├── docker-compose.yml    Self-hosted deployment
└── tests/                Offline unit and contract tests
```

## Engineering rules

1. No external model-provider fallback.
2. No claim of model sovereignty without SUPY-owned weights and provenance.
3. No model-generated command executes directly on the host or operating system.
4. No dataset enters training without schema, license and quality review.
5. Every model release must publish evaluation scope and limitations.
6. A successful build is not proof of model quality or production readiness.

## License

Source code: GPL-3.0-or-later. Dataset and model artifact terms are documented separately.

<div align="center">

**SUPY AI — Intelligence, engineered independently.**

</div>
