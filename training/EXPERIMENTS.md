# SUPY AI — Research experiment log

## EXP-001: bilingual synthetic arithmetic (2026-12-28)

**Status:** completed; research-only; not a product model.

- Architecture: decoder-only Llama-family Transformer.
- Parameters: 2,955,008.
- Initialization: random, deterministic seed 42; no downloaded/pretrained weights.
- Training: 8 CPU epochs; 1,162 training records and 138 validation records.
- Data: 710 unique integer arithmetic tuples, represented in Arabic and English; addition, non-negative subtraction and multiplication. Generated locally under CC0-1.0.
- Held-out test: 120 records.
- Training loss: 0.4825.
- Exact-match: 31 / 120 = **25.83%**.
- Checkpoint: [GitHub Actions artifact](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52192283142/artifacts/18008962859) (75,459,866 bytes; expires after 30 days).
- Run: [workflow details](https://github.com/youssefali-sudo/SUPY-AI/actions/runs/52192283142).
- Commit: `b666c6d9f419f2920aaeed2bf85d1bb07d5741bf`.

### Interpretation

The run proves the repository can generate a deterministic dataset, train a small model from random initialization, save finite safetensors weights, and evaluate a held-out split. The 25.83% exact-match score is weak. It does not establish reliable arithmetic, conversational ability, broad reasoning, Arabic fluency, coding ability, or parity with any commercial model.

The data is synthetic and narrow. A model trained on this experiment must not be presented as a general assistant. The test set is small, and exact-match is a narrow metric. The experiment is not a benchmark comparison.

### Next research gates

1. Report results by language and operation, not only one aggregate score.
2. Improve training/evaluation diagnostics and verify decoding behavior.
3. Add independently reviewed and legally approved language/code datasets.
4. Keep test examples isolated from tokenizer training and optimization.
5. Scale model size only after data quality and evaluation justify it.

No pretrained weights or external inference API were used in this experiment.
