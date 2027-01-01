# HighNode release readiness

**Assessment date:** 2026-12-28  
**Decision:** ready for a labelled public source/research preview once the exact tagged release workflow passes. Not ready for a hosted public assistant/API or model-weight release.

## Ready for a source preview

- Public source repository, documentation, license and contribution guidance.
- Python unit/contract tests and CI.
- C++17 reference sampler and Rust untrusted-intent policy crate with tests.
- Dataset validation/preparation utilities and synthetic-data generation scripts.
- Reproducible small CPU research workflows and documented experiment records.
- Local-only checkpoint runtime, optional authenticated API scaffold and static self-hosted UI.
- 10.093B dense architecture blueprint with a parameter-count CI check that does not allocate model weights.
- Tag-triggered source-release workflow that reruns Python/C++/Rust checks and publishes a source archive with SHA-256 checksum.

## Not ready for a hosted product or model release

- No trained 10B checkpoint and no validated general-purpose Arabic/English assistant.
- Existing small-model experiments are narrow synthetic pipeline tests; the documented 3.08M run achieved 12.38% exact match on its held-out synthetic task set.
- No approved, representative large-scale pretraining corpus.
- No production-grade public serving deployment, monitoring, abuse controls, rate limits, privacy operations or service-level commitments.
- No completed quantization, GGUF/ONNX conversion or inference parity tests.
- C++ is not a complete Transformer inference engine; Rust intent checks are not a complete OS authorization broker.
- Static UI is not a hosted service. A browser-entered bearer key is visible to that browser user; never embed a shared privileged key in a public client.

## Release lanes

1. **Source/research preview:** permitted when the exact tag passes the source-release workflow and the limitations above remain visible.
2. **Hosted assistant/API:** blocked until a capable checkpoint, robust authentication boundary, rate limiting, request/body limits, monitoring, privacy policy, abuse response, TLS/reverse proxy configuration and load/security tests exist.
3. **Model-weight release:** blocked until a real checkpoint is selected, fully evaluated, and accompanied by tokenizer/config/data provenance, license review, safety review and reproducible inference instructions.

## Evidence required before model release

- [ ] Approved dataset inventory with source, license, collection date, language, filtering and deduplication.
- [ ] Arabic MSA, Egyptian Arabic, English, code, reasoning, factuality and safety evaluations.
- [ ] Offline checkpoint load and deterministic smoke inference.
- [ ] Peak RAM/VRAM, latency, throughput and context limits measured on named hardware.
- [ ] Training manifests with hardware, software versions, seeds, tokens, steps, optimizer settings and data hashes.
- [ ] Weight, tokenizer, dataset and source-code licenses reviewed separately.
- [ ] Stable versioning and checksums for every released artifact.

See [the publication guide](PUBLICATION_GUIDE.md) for the exact GitHub release steps.
