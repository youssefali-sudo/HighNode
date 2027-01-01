# HighNode — Research experiment log

All results below are narrow synthetic arithmetic experiments, not general language-model benchmarks.

## EXP-001: bilingual synthetic arithmetic baseline

**Status:** completed; research-only.

- Run: [GitHub Actions run 52192283142](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52192283142).
- Artifact: [supy-ai-arithmetic-research-checkpoint](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52192283142/artifacts/18008962859) (temporary GitHub Actions artifact).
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

- Run: [GitHub Actions run 52193632663](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52193632663).
- Artifact: [supy-ai-arithmetic-research-checkpoint](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52193632663/artifacts/18010255310) (temporary GitHub Actions artifact).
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

- Run: [GitHub Actions run 52264275260](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52264275260).
- Artifact: [supy-ai-multidomain-research-checkpoint](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52264275260/artifacts/18038086658) (temporary artifact; 78.9 MB).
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

- Run: [GitHub Actions run 52264281085](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52264281085).
- Artifact: [supy-ai-arithmetic-research-checkpoint](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52264281085/artifacts/18036709354) (temporary artifact; 75.7 MB).
- Commit: `b15fd5b8d76fcb4c6f8dd5e1d3ad7b50747a9b09`.
- Parameters: 2,955,008; random initialization.
- Training: 8 CPU epochs, 1,162 synthetic training records; 138 validation records.
- Train loss: 1.10529.
- Held-out test: 120 cases; accepted-answer rate **0%**, normalized exact match **0%**, mean reference token F1 **0%**.

The checkpoint is finite and downloadable, but its measured output quality is not acceptable for assistant use.


## EXP-006: assistant-only arithmetic pipeline with confidence reporting

**Status:** workflow completed successfully; measured task quality remains weak.

- Run: [GitHub Actions run 52269287854](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52269287854).
- Artifact: [supy-ai-arithmetic-research-checkpoint](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52269287854/artifacts/18038407857) (temporary artifact; 75.7 MB).
- Commit used by run: `9bc30516a02a91a003895dd4fdc6e9dd47cc3c7d`.
- Parameters: 2,955,008; random initialization, seed 42.
- Training: 8 CPU epochs on the fixed synthetic bilingual arithmetic dataset; assistant-only loss enabled.
- Train loss: 1.13178; final validation loss reported by the trainer at epoch 8: 0.68196.
- Held-out test: 120 cases; accepted answers **25 / 120 = 20.83%**; normalized exact match **20.83%**; mean reference token F1 **0.208333**.
- Language slices: Arabic 14 / 60 = 23.33% (95% Wilson CI: 14.44%–35.44%); English 11 / 60 = 18.33% (95% Wilson CI: 10.56%–29.92%). Overall 95% Wilson CI: 14.53%–28.95%.

The aggregate is highly imbalanced by language and must not be interpreted as bilingual competence. The test set is small and synthetic. This result is below the earlier baseline and should remain visible rather than being replaced by a more favorable run.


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

## EXP-005: chat serialization alignment follow-up

**Status:** workflow completed successfully; measurable improvement on the same narrow synthetic held-out suite.

- Run: [GitHub Actions run 52266041556](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52266041556).
- Artifact: [supy-ai-multidomain-research-checkpoint](https://github.com/youssefali-sudo/HighNode-AI/actions/runs/52266041556/artifacts/18038775633) (temporary artifact; 78.9 MB; expires 2027-01-27).
- Commit used by run: \`3188e3d6b801bfa12fcfcc91e4038be10a400bc2\`.
- Parameters: 3,082,496; random initialization.
- Training: 10 CPU epochs, 4,176 synthetic bilingual records; 528 validation records.
- Objective: assistant-only loss; 9,026 supervised training tokens and 1,164 supervised validation tokens; zero examples without assistant targets.
- Train loss: 0.82642; validation loss: 0.94806.
- Held-out test: 520 cases; accepted answers **289 / 520 = 55.58%**; normalized exact match **55.58%**; mean reference token F1 **0.555769**.
- Category results: Arabic arithmetic 55.61% (114/205); English arithmetic 53.66% (110/205); Arabic Python-output 70% (28/40); English Python-output 72.5% (29/40); string transformations 33.33% (4/12 in each language); Boolean logic 0% (0/3 in each language).

This run followed alignment of the training serializer and tokenizer chat template: each assistant answer receives an EOS marker, and the generation prompt ends with the same assistant role prefix used in training. It is a promising measured change on this synthetic benchmark, not evidence of general language ability. The previous 0% result remains recorded above; do not erase it or infer causation from one run alone.

## Follow-up gates

1. Add an automated contract test that proves inference prompts are the exact prefix of the corresponding training-formatted conversation.
2. Run at least two fixed-seed repetitions before treating the 55.58% result as stable.
3. Add qualitative review of synthetic failures and expand Boolean/string test coverage before tuning those tasks.
4. Keep arithmetic, code-output, logic, Arabic, and English results separate; do not let the arithmetic-heavy aggregate hide weak categories.
