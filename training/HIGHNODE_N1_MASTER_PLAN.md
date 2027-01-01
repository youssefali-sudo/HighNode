# HighNode n-1 — Model Research and Capability Program

**Status: research plan. HighNode n-1 is not a trained checkpoint, release, or claim of parity with leading models.**

## Mission

Build a genuinely capable, Arabic-first general-purpose model that can also work well in English and code. Target capabilities include conversation, instruction following, mathematics, science, software engineering, long-context document work, structured outputs, tool use, and source-grounded research.

The ambition is to compete with leading general models. Superiority is an unproven long-term research goal, not a current capability claim. A model only earns that claim through reproducible, independent, contamination-controlled evaluation against named baselines.

## What exists today

- A 3.08M-parameter random-initialization research checkpoint from completed CPU run 37 (10 epochs; 0.832220 train loss, 0.916673 validation loss, 53.846% on its narrow 520-case synthetic test).
- A narrow synthetic bilingual dataset and local training/evaluation pipeline. The score is not a general-language capability measure.
- A 1.8B-class configuration and a roughly 10.09B architecture blueprint; neither is a trained checkpoint.
- A tokenizer experiment, local Transformers runtime, SUSU666 retrieval, and an optional consent-gated hybrid API.

The existing small model's synthetic benchmark results are weak. The latest fully documented run 37 scored 53.846% (280/520) on a narrow synthetic test; earlier runs include 0% and other historical scores. These results are not comparable with public LLM leaderboards and do not demonstrate broad competence. Keep every run and failure in the experiment log.

## Non-negotiable research principles

1. Never call randomly initialized weights a trained model.
2. Never equate parameter count, training loss, or a green CI run with intelligence.
3. Keep training, validation, and final test sources isolated; deduplicate before splitting and audit contamination.
4. Record source, license, consent, language, date, hashes, filtering, and transformations for every dataset.
5. Do not scrape private, paywalled, or restricted material. Use public-domain, permissively licensed, properly licensed, or explicitly consented data.
6. Publish complete model cards, dataset cards, training manifests, evaluation protocols, limitations, and known failure cases.
7. Evaluate Arabic MSA, Egyptian Arabic, English, and code separately; do not hide weak language slices inside averages.
8. For high-stakes domains, require source-grounded retrieval, calibrated uncertainty, and human review. The model must not present itself as a professional.
9. Keep model training separate from retrieval and tools. SUSU666, calculators, code analyzers, and search may improve the product, but their results must not be misreported as the base model's unaided capability.
10. No autonomous execution of generated code or consequential tool actions without explicit, scoped authorization.

## Model development sequence

### Gate 0 — Reproducibility and correctness (current)

- Fix the API routing/readiness contract and test explicit Local / Online / Auto selection.
- Verify tokenizer special tokens, chat-template parity, EOS handling, label masks, context limits, and deterministic decoding.
- Add golden tests for Arabic normalization, structured output, answer extraction, and malformed conversations.
- Produce a single machine-readable experiment manifest linking code commit, model config, tokenizer hash, dataset hashes, seed, library versions, hardware, training settings, and evaluation report.

**Exit gate:** clean CI, repeatable tiny run, zero data leakage, and consistent evaluation output.

### Gate 1 — Data before scale

Build legally reviewable, balanced, deduplicated corpora covering:

- Arabic MSA and Egyptian Arabic, including spelling and dialect variation.
- English general language and technical writing.
- Mathematics, physics, chemistry, biology, history, geography, economics, and other school/university topics.
- High-quality code, tests, documentation, debugging traces, and permissively licensed repositories.
- Multi-turn instruction following, summarization, extraction, translation, and structured JSON.
- Long-document question answering with evidence spans and source references.

Every record needs provenance and license metadata. Keep synthetic examples for unit tests, not as a substitute for natural-language pretraining.

**Exit gate:** independently reviewed samples, documented license coverage, deduplication report, balanced language/domain counts, and clean train/validation/test separation.

### Gate 2 — Tokenizer and architecture experiments

- Compare byte-level BPE vocabularies (32k and 64k) on held-out Arabic, English, and code text.
- Measure fertility, unknown-token rate, round-trip correctness, and per-language compression.
- Retain the Llama-family decoder baseline (RMSNorm, RoPE, GQA, SwiGLU) while testing changes one at a time.
- Add architecture/config validation and estimate parameter count, optimizer state, activation memory, and KV cache before any run.
- Use a small-to-medium scaling ladder; do not jump from the 3M smoke model straight to 10B.
- Keep the 10B config as a blueprint until a qualified data and accelerator plan exists.

**Exit gate:** tokenizer quality report, verified config counts, stable tiny/intermediate training, and measured resource profile.

### Gate 3 — Pretraining

- Train a base model on licensed, deduplicated multilingual and code corpora.
- Use streaming/sharded data, deterministic sampling, packed sequences, mixed precision where supported, gradient checkpointing, optimizer-state sharding, and resumable checkpoints.
- Track tokens seen, effective tokens/sec, loss by domain/language, gradient norms, optimizer state, peak memory, failures, and energy/cost where measurable.
- Validate on held-out natural text and task sets; stop scaling if data quality or validation performance regresses.
- Never use the final benchmark set to select hyperparameters.

**Exit gate:** stable loss curves, reproducible checkpoint resume, no train/test contamination, and meaningful held-out language-model improvements.

### Gate 4 — Assistant post-training

Use distinct, documented stages:

1. Supervised fine-tuning on high-quality multi-turn instruction and response data.
2. Tool-use training for structured, permission-scoped calls; tool output is untrusted input.
3. Preference optimization (for example DPO) only with quality-controlled preference pairs and a documented objective.
4. Safety and refusal tuning with adversarial evaluation and balanced false-positive/false-negative review.
5. Continued correction cycles based on held-out error analysis, not benchmark memorization.

A teacher-generated or distilled dataset may be used only when its terms permit it and provenance is recorded. Distillation does not make the model's underlying capability independent of the teacher.

**Exit gate:** human-rated instruction-following gains, safety regression checks, and held-out task improvements.

### Gate 5 — Long context, tools, and multimodality

- Extend context gradually after measuring attention/memory cost and retrieval accuracy.
- Integrate SUSU666 for citation-backed document retrieval and source navigation.
- Keep web research and external providers opt-in and clearly separated from native model inference.
- Add image, audio, and video understanding only with suitable licensed datasets, modality-specific encoders, and independent evaluation.
- Keep deterministic tools (calculator, code parser, search) as auditable tools, not hidden model claims.

**Exit gate:** source attribution accuracy, retrieval recall/precision, long-context needle tests, and modality-specific human review.

### Gate 6 — Release and competitive evaluation

Compare the exact HighNode checkpoint and named baselines on the same prompts, tool permissions, context limits, decoding settings, and hardware classes. Publish:

- Multiple benchmark suites and version identifiers.
- Arabic MSA, Egyptian Arabic, English, code, math, science, reasoning, long-context, and structured-output slices.
- Human blind preference evaluation with sample size, rubric, inter-rater agreement, and confidence intervals.
- Factuality, citation precision/recall, calibration, refusal quality, privacy, and prompt-injection results.
- Latency, time-to-first-token, throughput, peak RAM/VRAM, model size, and energy/cost.
- Full provenance, contamination checks, confidence intervals, and known limitations.

Only claim superiority where HighNode n-1 has a statistically credible, repeatable advantage on the named evaluation. A single benchmark score is never enough.

## Compute and delivery reality

A multi-billion-parameter model trained from scratch requires a very large amount of clean training data, accelerator memory, sustained compute, engineering time, and inference optimization. A free CI runner or tablet can edit code, validate datasets, run small tests, and inspect reports; it cannot train a competitive 10B-class model from scratch.

The repository should therefore support two independent tracks:

- **Research track:** local, reproducible code/data/evaluation and checkpoint manifests.
- **Product track:** HighNode applications use local models when available, plus optional user-configured online providers and SUSU666 tools with explicit consent.

Do not imply that the product track makes the native HighNode checkpoint stronger than it is.

## Immediate implementation queue

1. Repair and test API provider readiness and per-request routing.
2. Add HighNode n-1 experiment manifest and benchmark protocol.
3. Add a tokenizer evaluation report (Arabic/English/code fertility and round-trip).
4. Add model-config resource estimates and block accidental large initialization on low-memory CI.
5. Add natural-language dataset provenance and deduplication gates.
6. Add human-reviewable benchmark packs and baseline comparison reports.
7. Only then design the first serious training run around approved data and measured accelerator resources.

## Definition of done

HighNode n-1 is a release candidate only when it has a trained and reproducible checkpoint, independently reviewed data provenance, assistant post-training, strong held-out results across languages/domains, robust safety/privacy tests, documented inference requirements, and a model card that matches measured reality.
