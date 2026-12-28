# SUPY AI Roadmap

- [x] Independent repository and identity
- [x] Configurable Transformer architecture scaffold and analytical parameter estimator
- [x] Dataset JSONL validation and sample corpus
- [x] Local-only inference contract
- [x] CI foundation
- [x] Local dataset preparation utility with explicit license allow-list, exact deduplication, stable splits and manifest
- [ ] Approved Arabic/Egyptian/English licensed corpus
- [x] Tokenizer trainer with role chat template and corpus provenance manifest
- [x] Tokenizer round-trip and language coverage evaluation utility
- [ ] Train and evaluate SUPY tokenizer on an approved representative corpus
- [x] Tiny-model CPU smoke training completed
- [x] 2.96M bilingual synthetic arithmetic experiment trained and evaluated
- [x] Research checkpoint artifact and reproducibility report uploaded
- [ ] Improve held-out arithmetic exact-match beyond the current 25.83% baseline
- [x] Generate and validate a deterministic bilingual synthetic suite across arithmetic, Boolean logic, string transforms and Python-output tasks
- [x] Complete five-epoch 3.08M multi-domain CPU research training and held-out evaluation (12.38% exact match; research baseline only)
- [ ] Build a diverse, reviewed Arabic/Egyptian/English/code corpus
- [x] Add and analytically validate a ~10.093B dense GQA architecture blueprint (not trained)\n- [ ] Build distributed GPU training backend with checkpoint recovery and hardware preflight\n- [ ] Qualify GPU compute and large approved pretraining corpus\n- [ ] Reproducible 10B pretraining
- [ ] Instruction and safety tuning
- [x] Local evaluation harness with exact-match, category and latency reporting scaffold\n- [x] Multi-domain CPU research-training workflow and per-category held-out evaluation pipeline
- [ ] Quality, privacy and performance report
- [ ] Quantization and GGUF/ONNX parity tests
- [ ] Standalone deployment
- [ ] Optional authenticated SUPY OS broker

A milestone is complete only with reproducible evidence. The arithmetic checkpoint is a narrow research artifact, not a general assistant; see [training/EXPERIMENTS.md](training/EXPERIMENTS.md).


- [x] C++17 deterministic CPU sampling reference with contract tests
- [x] Rust untrusted-intent policy gate with deny-by-default tests
- [x] Polyglot CI for native C++ and Rust components
- [ ] CUDA kernels with CPU parity tests on suitable GPU CI
- [ ] C++ Transformer inference engine and tokenizer parity
- [ ] Quantized inference benchmarks on declared hardware
- [ ] TypeScript typed streaming client and protocol tests
