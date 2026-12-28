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
