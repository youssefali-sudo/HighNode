# Dataset quality gates

The synthetic arithmetic generator is a pipeline fixture, not a language-model
corpus. Its regression tests check deterministic output, exact arithmetic
ground truth, bilingual pairing, split isolation, and balanced language counts.

Run the checks with:

```bash
python -m unittest tests.test_synthetic_data -v
python scripts/generate_synthetic_arithmetic.py --output-dir /tmp/supy-arithmetic
```

A green generator test verifies the data-generation code only. It does not
measure model capability. Model evaluation remains held out and must report
per-language/per-operation results; low scores remain visible rather than being
relabelled as successful model quality.
