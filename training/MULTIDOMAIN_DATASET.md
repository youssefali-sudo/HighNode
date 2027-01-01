# HighNode multi-domain synthetic dataset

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

## Training protocol

The CPU research workflow initializes a fresh approximately 3M-parameter model from random weights, trains its tokenizer on the training split only, and evaluates on the held-out test split. Run 37 (GitHub Actions run `53218376906`) completed successfully with assistant-only loss: 4,176 training records, 528 validation records, 10 epochs, train loss 0.832220, validation loss 0.916673, and 280/520 normalized exact matches (53.846%) on the synthetic test set. The checkpoint has 3,082,496 parameters. The reproducibility record is [`HIGHNODE_N1_CPU_RUN_37.md`](reports/HIGHNODE_N1_CPU_RUN_37.md).

Earlier 0/520 and other experiment results remain historical comparisons; they are not the latest run. This remains a controlled synthetic experiment, not natural-language pretraining. The test set is narrow and shares task templates/operators with training, so the score must not be read as generalization to open-ended language. Do not tune hyperparameters against the held-out test split; use validation loss for experiment selection and preserve test data for final comparison.

## Recorded experiment: expanded dataset, assistant-only loss

On 2026-12-28, a five-epoch CPU run trained a 3,082,496-parameter model on 4,176 synthetic training records and 528 validation records. Train loss was 1.1621 and validation loss 0.9544. Held-out exact match was 0/520 (0%). The checkpoint and reports were uploaded as a temporary GitHub Actions artifact. This result indicates that the assistant-only setup did not learn the tested answer patterns adequately.

## Earlier baseline

An earlier five-epoch CPU run trained the same approximate model size from random initialization on 1,636 synthetic bilingual training records, with 202 validation records. On 210 held-out cases it achieved 26 exact matches (12.38%). Category-level scores are available in that run's artifact; Boolean logic had only three test cases per language, so that slice is especially noisy. This establishes a reproducible training/evaluation pipeline, not assistant quality.

## Current follow-up

Run 37 is a completed pipeline checkpoint, not a release candidate. The next experiment must first improve the benchmark: add independently authored natural-language prompts, hold out task templates and value ranges, report Arabic and English separately, and manually review errors. Do not simply increase epochs on the same synthetic set. See [`MULTILINGUAL_CORPUS_PLAN.md`](MULTILINGUAL_CORPUS_PLAN.md) for source approval, privacy, language coverage, deduplication, split isolation, and release-manifest gates. No external corpus is claimed as collected or approved.

## Interpretation

A successful workflow means code ran, a finite checkpoint was saved, and the evaluation protocol completed. It does not mean the model is useful, fluent, safe, or ready for users. Any claim of assistant capability requires representative natural-language data, independent held-out evaluation, human review, and safety testing.
