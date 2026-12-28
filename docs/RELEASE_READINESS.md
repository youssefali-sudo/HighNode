# SUPY AI release readiness

**Assessment date:** 2026-12-28  
**Current decision:** suitable for a clearly labelled public research repository; not ready for a public model/API product release.

## What is ready to publish

- Source repository and project documentation.
- Python unit/contract tests and CI workflow.
- C++17 reference sampler and Rust untrusted-intent policy gate, each with tests.
- Dataset validation/preparation utilities and synthetic-data generation script.
- Reproducible small CPU research workflows and experiment records.
- Local-only checkpoint runtime and optional authenticated API scaffold.
- Static Arabic RTL UI for self-hosted testing.

## What is not ready

- No trained 1.5B–3B model.
- No validated general-purpose Arabic/English assistant.
- Current arithmetic results are weak: EXP-001 25.83%; EXP-002 0%.
- No approved, representative, broad training corpus.
- No production-grade serving deployment, operational monitoring, abuse controls, rate limits or service-level commitments.
- No completed quantization, GGUF/ONNX conversion or inference parity tests.
- C++ is not yet a complete Transformer inference engine; Rust intent checks are not a complete OS authorization broker.
- Static UI is not a hosted service. A browser-entered bearer key is visible to that browser user; do not embed a shared privileged key in a public client.

## Safe publication modes

1. **Public source/research release:** allowed when repository checks pass and the README/model card clearly label the model as experimental and not for production.
2. **Public hosted assistant/API:** blocked until a capable checkpoint, robust auth boundary, rate limiting, request limits, monitoring, privacy policy, abuse response, TLS/reverse proxy configuration and load/security testing exist.
3. **Model-weight release:** blocked until a checkpoint is selected, fully evaluated, accompanied by tokenizer/config/data provenance, license review, safety review and reproducible inference instructions.

## Release gate checklist

- [ ] CI, security and native C++/Rust workflows pass on the exact release commit.
- [ ] Model card, experiment log and README match the exact artifact and measured results.
- [ ] Dataset sources, licenses, provenance and split isolation are reviewed.
- [ ] Arabic MSA, Egyptian Arabic, English, code, reasoning and safety evaluations are published.
- [ ] Checkpoint loads offline from a clean environment and deterministic smoke inference is recorded.
- [ ] Peak RAM/VRAM, latency, throughput and context limits are measured on named hardware.
- [ ] Public API threat model, authentication, rate limiting, request/body limits and operational controls are tested.
- [ ] Weight, tokenizer, dataset and source-code licenses are reviewed separately.
- [ ] Release assets have stable versioning and checksums; temporary CI artifacts are not treated as permanent releases.

## Current recommendation

Publish the repository as an **early research / engineering preview**, not as a finished AI model. Keep the API local/self-hosted and do not invite general users to rely on the current checkpoints. Reassess product release only after the blocked gates have evidence.
