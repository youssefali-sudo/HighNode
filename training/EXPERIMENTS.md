# SUPY AI — Research experiment log

All results below are narrow synthetic arithmetic experiments, not general language-model benchmarks.

## EXP-001: bilingual synthetic arithmetic baseline

**Status:** completed; research-only.

- Run: [GitHub Actions run 52192283142](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52192283142).
- Artifact: [supy-ai-arithmetic-research-checkpoint](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52192283142/artifacts/18008962859) (temporary GitHub Actions artifact).
- Commit: `b666c6d9f419f2920aaeed2bf85d1bb07d5741bf`.
- Architecture: decoder-only Llama-family Transformer.
- Parameters: 2,955,008.
- Initialization: random, deterministic seed 42; no downloaded/pretrained weights.
- Training: 8 CPU epochs; generated Arabic/English addition, non-negative subtraction and multiplication examples.
- Held-out test: 120 records.
- Exact-match: 31 / 120 = **25.83%**.

This score is weak and does not establish reliable arithmetic, conversation, Arabic fluency, coding ability, broad reasoning or parity with any other model.

## EXP-002: assistant-only-loss follow-up

**Status:** workflow completed successfully; model quality failed the arithmetic gate.

- Run: [GitHub Actions run 52193632663](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52193632663).
- Artifact: [supy-ai-arithmetic-research-checkpoint](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52193632663/artifacts/18010255310) (temporary GitHub Actions artifact).
- Commit used by run: `8febbddecf2cf8101b3ce071b77736c72bfd1991`.
- Parameters: 2,955,008.
- Initialization: random; no external pretrained weights.
- Training: 8 CPU epochs with assistant-only token loss.
- Held-out test: 120 records.
- Training loss: 1.10748.
- Exact-match: **0 / 120 = 0%**.

The workflow's green status means the pipeline ran and produced a finite checkpoint; it does not mean the model passed its quality test. This result is a regression in the measured task and must remain visible in the project record.


## EXP-003: expanded multi-domain assistant-only run

**Status:** workflow completed successfully; model quality failed the held-out gate.

- Run: [GitHub Actions run 52264275260](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52264275260).
- Artifact: [supy-ai-multidomain-research-checkpoint](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52264275260/artifacts/18038086658) (temporary artifact; 78.9 MB).
- Commit: `2470e58a4c0d787121109e7fec4e45f36c8af1b1`.
- Parameters: 3,082,496; random initialization.
- Training: 10 CPU epochs, 4,176 synthetic bilingual records; 528 validation records.
- Objective: assistant-only loss enabled.
- Assistant targets: 9,026 training tokens and 1,164 validation tokens; zero examples without target tokens.
- Train loss: 0.83567; validation loss: 0.92411.
- Held-out test: 520 cases; accepted-answer rate **0%**, normalized exact match **0%**, mean reference token F1 **0%**.

This confirms that target masking and coverage checks execute, but the model did not learn the measured bounded tasks adequately.

## EXP-004: extended synthetic arithmetic with target coverage checks

**Status:** workflow completed successfully; model quality failed the held-out gate.

- Run: [GitHub Actions run 52264281085](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52264281085).
- Artifact: [supy-ai-arithmetic-research-checkpoint](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52264281085/artifacts/18036709354) (temporary artifact; 75.7 MB).
- Commit: `b15fd5b8d76fcb4c6f8dd5e1d3ad7b50747a9b09`.
- Parameters: 2,955,008; random initialization.
- Training: 8 CPU epochs, 1,162 synthetic training records; 138 validation records.
- Train loss: 1.10529.
- Held-out test: 120 cases; accepted-answer rate **0%**, normalized exact match **0%**, mean reference token F1 **0%**.

The checkpoint is finite and downloadable, but its measured output quality is not acceptable for assistant use.

## Interpretation

The experiments prove that the repository can generate deterministic data, train a small model from random initialization, save safetensors weights and run a held-out evaluation. They also show that successful training infrastructure does not guarantee useful output. The synthetic task is too narrow to represent natural language or assistant quality.

Neither checkpoint should be presented as a general assistant. Test sets are small, synthetic and limited to arithmetic. These results are not benchmark comparisons.

## Next research gates

1. Diagnose tokenization, chat-template formatting, answer extraction and decoding before further training.
2. Add per-language and per-operation reports and qualitative error analysis.
3. Build independently reviewed and legally approved Arabic/Egyptian/English/code corpora.
4. Keep test examples isolated from tokenizer training and optimization.
5. Require a stable, repeatable improvement on held-out tests before increasing model size.
6. Only then evaluate whether compute and data justify scaling.
