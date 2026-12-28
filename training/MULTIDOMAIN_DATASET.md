# SUPY AI multi-domain synthetic dataset

The generator in `scripts/generate_synthetic_multidomain.py` creates reproducible CC0-1.0 bilingual examples for four narrow task families:

- arithmetic (addition and non-negative subtraction)
- Boolean truth tables (AND, OR, XOR, equality and NOT)
- string transformations (reverse, uppercase and character count)
- small Python expression output (addition and multiplication)

All expected answers are calculated by explicit rules in the generator. Generated Python snippets are never executed. Arabic and English variants of each task group are assigned to the same split using a stable hash. The tokenizer corpus is built from the training split only; evaluation cases come only from the held-out test split.

This dataset is intended to test pipeline breadth and category reporting, not to claim general language competence, factual knowledge, programming skill, or broad reasoning. Exact-match scores are narrow and should be accompanied by manual error review before any quality claim.

Run:

```bash
python scripts/generate_synthetic_multidomain.py --output-dir artifacts/multidomain --seed 42
python scripts/validate_dataset.py --input artifacts/multidomain/train.jsonl
python scripts/validate_dataset.py --input artifacts/multidomain/validation.jsonl
python scripts/validate_dataset.py --input artifacts/multidomain/test.jsonl
```
