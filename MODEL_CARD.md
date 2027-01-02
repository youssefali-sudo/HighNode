# HighNode Model Card — Research status

**Status:** No production or general-purpose HighNode model has been released. The approximately 10.093B-parameter dense architecture is a blueprint only; it has not been instantiated as a trained checkpoint.

## Intended direction

- Architecture direction: decoder-only Transformer with grouped-query attention.
- Target languages: Arabic (including Egyptian Arabic) and English.
- Target tasks: conversation, instruction following, programming, reasoning-oriented workflows and structured output.

## Actual artifacts and experiments

The repository has produced small checkpoints from random initialization. They are engineering experiments, not foundation models.

- **Latest documented CPU experiment (Run 37):** 3,082,496 parameters; 10 epochs over 4,176 synthetic bilingual training records, with 528 validation records; train loss 0.83222 and validation loss 0.91667.
- **Held-out synthetic test:** 280 / 520 accepted answers (**53.846%**). This is a narrow generated benchmark, not a natural-language or general assistant evaluation.
- **Initialization:** random; no downloaded pretrained weights.
- **Earlier experiments:** EXP-001 and EXP-002 are retained in [training/EXPERIMENTS.md](training/EXPERIMENTS.md), including a 25.83% baseline and a 0% regression. Historical failures are not discarded.

The Run 37 score must not be compared with public LLM leaderboards or interpreted as evidence of broad Arabic, English, coding, reasoning, or factual capability. The benchmark is synthetic and narrow.

## Not established

No evidence currently establishes reliable general conversation, Arabic fluency, Egyptian dialect competence, coding ability, broad reasoning, factual reliability, safety robustness, commercial-model parity, or performance on real-world user prompts. The 10B blueprint has not been trained.

## Data and training

The documented CPU experiments use generated synthetic examples and random initialization. A broad, independently reviewed, legally approved multilingual pretraining corpus has not yet been curated. Every future dataset must include provenance, licensing, deduplication, and train/validation/test separation.

## Risks and limitations

Potential risks include hallucination, incorrect code, weak language coverage, memorization, unsafe completions and prompt injection. Model output is untrusted data and must never be treated as authority to execute tools or host commands.

## Intended use

Current checkpoints are for engineering experiments and pipeline debugging only. Do not deploy them as a public assistant, use them for consequential decisions, or market them as equivalent to a general-purpose language model.

## Required evaluation before release

Evaluate Arabic MSA, Egyptian Arabic, English, code, factuality, reasoning, structured-output validity, refusal robustness, prompt injection, privacy/memorization, latency and peak RAM/VRAM. Publish dataset provenance, model/tokenizer revisions, hardware, decoding settings and reproducible commands. Compare against named baselines only with fair, documented protocols.
