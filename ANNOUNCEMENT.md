# HighNode — Project Announcement

> **An independently engineered AI project. Native clients. One first-party engine.**

HighNode is being developed around its own model, tokenizer, training pipeline and inference runtime. The product direction is focused on Android, Windows and self-hosted Docker inference — not a browser chat website.

## Get the builds

| Platform | Build | Download / setup |
|---|---|---|
| Android | Debug APK · build completed | [Open Android build](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52253300227) |
| Windows | Portable x64 executable · build completed | [Open Windows build](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52252908394) |
| Docker | Self-hosted inference service | [Docker deployment guide](docs/CLOUD_DEPLOYMENT.md) · [Container build status](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52252897406) |

**Artifact note:** Android and Windows outputs are CI test builds, not signed store releases. GitHub Actions artifacts are temporary and expire; open the corresponding run, then download the artifact from its Artifacts section.

## Before installing

- The Android and Windows clients connect to a separately hosted HighNode engine.
- They do not contain model weights or run a complete language model locally.
- A public production inference server is not currently provisioned.
- Docker is the self-hosting route and requires a compatible HighNode checkpoint plus an API key.
- The current model experiments are research baselines, not a general-purpose assistant.

## Project links

- [Source code](https://github.com/youssefali-sudo/HighNode-AI)
- [Developer profile](https://github.com/youssefali-sudo)
- [Report a bug / contact the project](https://github.com/youssefali-sudo/HighNode-AI/issues)
- [Architecture](docs/ARCHITECTURE.md) · [Roadmap](ROADMAP.md) · [Security](SECURITY.md)

*HighNode — Built independently. Growing deliberately.*
