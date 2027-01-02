# HighNode Roadmap

This roadmap separates implemented engineering from research goals. A checked box means the repository contains the implementation or reproducible evidence—not that the model matches a commercial assistant.

## Phase 1 — First-party multilingual model

- [x] Independent repository, identity, and local-only inference contract
- [x] Configurable Transformer scaffold and analytical ~10.093B parameter blueprint (not trained)
- [x] Dataset JSONL validation, deterministic synthetic data, deduplication, split checks, and provenance manifests
- [x] Tokenizer trainer, chat template, round-trip checks, and language-coverage utility
- [x] Tiny CPU smoke training and small synthetic bilingual research experiments
- [x] Local evaluation harness with normalized matching, acceptable answers, token-F1 diagnostics, categories, and latency
- [x] Single-node distributed training experiment scaffolding
- [ ] Approved, diverse Arabic MSA / Egyptian Arabic / English / code corpus
- [ ] Broader language-family corpus with documented licenses and native-language review
- [ ] Representative held-out evaluation for each supported language and task
- [ ] Diagnose weak synthetic-task results and improve reproducibility before scaling
- [ ] Production-grade distributed GPU training, sharded optimizer states, recovery, and hardware preflight
- [ ] Qualify multi-GPU compute and persistent checkpoint storage
- [ ] Reproducible large-scale pretraining, instruction tuning, and safety evaluation
- [ ] Publish model card, data statement, and benchmark report

## Phase 2 — Tools, coding, and multimodality

- [x] Web research adapter with bounded retrieval and untrusted-source handling
- [x] Rust deny-by-default untrusted-intent policy gate
- [x] Shared request-contract SDKs and tests for Go, TypeScript, Java 17, and C#/.NET 8
- [ ] Typed tool registry with explicit capability grants, timeouts, and audit records
- [ ] GitHub App/OAuth integration, initially read-only and repository-scoped
- [ ] User-reviewed diffs and explicit approval before repository writes
- [ ] Disposable code sandbox with strict CPU/RAM/time/network limits
- [ ] Code generation, review, testing, and debugging workflows
- [ ] Image understanding adapter and secure file-upload pipeline
- [ ] Image generation adapter, queued jobs, moderation, and output storage
- [ ] Video understanding/generation adapters with asynchronous jobs and cost limits
- [ ] Prompt-injection, permission-boundary, sandbox, and multimodal security tests

## Phase 3 — Public API and production platform

- [x] Authenticated local-checkpoint API scaffold (/v1/chat/completions, /v1/generate, /v1/research)
- [x] Dockerized self-hosting path and health/readiness endpoints
- [ ] Public API gateway, model listing, streaming, and stable error contracts
- [ ] User/project API keys with hashed storage, rotation, revocation, quotas, and rate limits
- [ ] Files, jobs, images, videos, and permissioned tools API
- [ ] SDKs, API reference, usage dashboard, and developer examples
- [ ] GPU inference scheduling, batching, autoscaling, and capacity monitoring
- [ ] Privacy, security, load, recovery, and cost reviews before public launch

## Native clients and runtime

- [x] Android debug client build workflow
- [x] Windows portable client build workflow
- [x] C++17 deterministic CPU sampling reference and contract tests
- [x] Rust policy gate and polyglot CI
- [ ] Signed release builds and verified update mechanism
- [ ] C++ inference engine and tokenizer parity
- [ ] Quantized inference benchmarks on declared hardware
- [ ] Optional authenticated HighNode OS broker

## Evidence and limitations

The completed model experiments are small, synthetic research baselines. They do not establish broad language competence, useful general conversation, reliable coding, or parity with Claude/DeepSeek. The ~10.093B configuration is a blueprint only. GitHub Actions is used for CI and small experiments, not massive foundation-model pretraining.

See:
- [Platform expansion blueprint](docs/PLATFORM_EXPANSION.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Cloud deployment and training preparation](docs/CLOUD_DEPLOYMENT.md)
- [Research experiment log](training/EXPERIMENTS.md)
- [Model card](MODEL_CARD.md)
