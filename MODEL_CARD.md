# HighNode Model Card — Research status

**Status:** No production or general-purpose HighNode model has been released. A ~10.093B dense architecture blueprint exists, but it has not been instantiated as a trained checkpoint.

## Intended direction

- Architecture: decoder-only Transformer. A dense ~10.093B GQA blueprint is documented; it is an untrained target specification.
- Target languages: Arabic (including Egyptian Arabic) and English.
- Target tasks: conversation, programming, reasoning-oriented workflows and structured output.

## Actual artifacts and experiments

The repository has produced approximately 2.96M-parameter checkpoints from random initialization on generated bilingual arithmetic data. They are narrow research artifacts, not foundation models.

- EXP-001 baseline: 25.83% exact match on 120 held-out synthetic arithmetic cases.
- EXP-002 assistant-only-loss experiment: 0% exact match on 120 held-out cases.
- Artifacts are stored in GitHub Actions with limited retention; they are not stable model releases or committed weights.

See [training/EXPERIMENTS.md](training/EXPERIMENTS.md) for run links, settings and limitations.

## Not established

No evidence currently establishes that the 10B blueprint has been trained, or reliable general conversation, Arabic fluency, Egyptian dialect competence, coding ability, broad reasoning, factual reliability, safety robustness, commercial-model parity, or performance on real-world user prompts.

## Data and training

The arithmetic examples are generated locally from integer rules and marked CC0-1.0. No third-party pretrained weights or external inference API are used in those experiments. This does not mean a broad training corpus has been curated or approved.

## Risks and limitations

Potential risks include hallucination, incorrect code, weak language coverage, memorization, unsafe completions and prompt injection. Model output is untrusted data and must never be treated as authority to execute tools or host commands.

## Required evaluation before release

Evaluate Arabic MSA, Egyptian Arabic, English, code, factuality, reasoning, structured-output validity, refusal robustness, prompt injection, privacy/memorization, latency and peak RAM/VRAM. Publish dataset provenance, model/tokenizer revisions, hardware, decoding settings and reproducible commands. Compare against named baselines only with fair, documented protocols.

## Intended use

Current checkpoints are for engineering experiments and pipeline debugging only. Do not deploy them as a public assistant, use them for consequential decisions, or market them as equivalent to a general-purpose language model.
