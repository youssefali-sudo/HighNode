# Publishing HighNode safely

## What this release process publishes

The repository is ready for a **source-code / research preview release** when the tagged source passes the release workflow. The workflow publishes a versioned source archive and SHA-256 checksum. It does not publish model weights, a hosted API, or a production assistant.

## Before creating a version tag

1. Open the repository Actions tab and confirm CI, Security and Polyglot Core are green on the exact `main` commit.
2. Review `README.md`, `MODEL_CARD.md`, `training/EXPERIMENTS.md` and `docs/RELEASE_READINESS.md`.
3. Confirm no secrets, private datasets, generated checkpoints or personal data are tracked.
4. Confirm all data used by any included experiment has documented provenance and license.
5. Confirm the release description says **research preview — not a trained 10B model**.

## Create a source release from GitHub

1. Open **Releases** in the repository.
2. Choose **Draft a new release** and create a new tag using semantic versioning, for example `v0.1.0`, targeting the reviewed `main` commit.
3. Use a title such as `HighNode v0.1.0 — Research Preview`.
4. Explain that this is source code and engineering infrastructure. Do not describe the 10B blueprint as trained or production-ready.
5. Publish the release. The `HighNode Source Release` workflow runs for tags beginning with `v`, repeats Python/C++/Rust checks, and attaches a source archive plus SHA-256 checksum.
6. Verify the workflow completed successfully and compare the downloaded archive checksum with the attached `.sha256` file.

## Deployment boundaries

- **Public repository:** appropriate for the research preview after checks pass.
- **Hosted chat/API:** not approved. The current UI is a self-hosted static client and the API scaffold is not hardened for public multi-user traffic. Never put a privileged shared API key in browser code.
- **Model weights:** no 10B checkpoint exists. Do not attach random initialization or tiny synthetic-task checkpoints as a general assistant.
- **Training:** the 10B configuration is an architecture specification. Do not run it through the free CPU smoke workflows.

## Release rollback

If a release archive or tag is wrong, mark the GitHub Release as a draft or remove the release entry, then correct the source and publish a new patch version. Do not silently replace a published model artifact; preserve checksums and version history.
