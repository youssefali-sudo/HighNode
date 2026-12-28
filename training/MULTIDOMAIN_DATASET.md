# SUPY AI multi-domain synthetic dataset

The generator in `scripts/generate_synthetic_multidomain.py` creates reproducible CC0-1.0 bilingual examples for four bounded task families: expanded integer arithmetic (including exact division, modulo, comparisons, and small powers), Boolean truth tables, string transformations, and small Python expression output.

All expected answers are calculated by explicit rules in the generator. Generated Python snippets are never executed. Arabic and English variants of each task group are assigned to the same split using a stable hash. The tokenizer corpus is built from the training split only; evaluation cases come only from the held-out test split.

This dataset tests pipeline breadth and category reporting. It does not establish general language competence, factual knowledge, programming skill, or broad reasoning. Exact-match scores are narrow and should be accompanied by manual error review before any quality claim.

## Generate and validate

```bash
python scripts/generate_synthetic_multidomain.py --output-dir artifacts/multidomain --seed 42
python scripts/validate_dataset.py --input artifacts/multidomain/train.jsonl
python scripts/validate_dataset.py --input artifacts/multidomain/validation.jsonl
python scripts/validate_dataset.py --input artifacts/multidomain/test.jsonl
```

## Train the research model

The `SUPY AI Multi-Domain CPU Research Training` workflow creates a fresh approximately 3M-parameter model, trains five CPU epochs from random initialization, and evaluates only on the held-out test split. It trains on the full prompt/answer sequence (not assistant-only loss), because the earlier assistant-only-loss arithmetic run scored 0/120. This is an experiment choice, not a claim that full-sequence loss is universally superior.

The workflow publishes a temporary checkpoint artifact and per-category metrics. The result remains research-only and must not be represented as general assistant capability.


## First multi-domain baseline (2026-12-28)

The five-epoch CPU run trained a 3,082,496-parameter model from random initialization on 1,636 synthetic bilingual training records, with 202 validation records. On 210 held-out cases it achieved 26 exact matches (12.38%). Category-level scores are in the run artifact; Boolean logic has only three test cases per language, so that slice is especially noisy. This establishes a reproducible training/evaluation pipeline, not assistant quality. The next experiment expands arithmetic and Python-output coverage with additional exact rule-generated cases. It remains synthetic and templated; the held-out test set must not be used to tune hyperparameters.
