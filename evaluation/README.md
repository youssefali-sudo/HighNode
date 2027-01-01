# Evaluation protocol

Do not publish a quality claim without a versioned dataset, reproducible command,
hardware disclosure and report. Track Arabic MSA, Egyptian Arabic, English,
code, reasoning, factuality, structured-output validity, refusal robustness,
prompt injection, memorization and privacy. Keep train/validation/test sources
separated and disclose contamination risks.

## Local evaluation harness

Prepare a UTF-8 JSONL file with one case per line. Use
`acceptable_answers` for human-reviewed equivalent answers, alternate spellings,
or valid short formulations:

```json
{"id":"ar-001","category":"arabic_msa","prompt":"ما عاصمة مصر؟","reference":"القاهرة","acceptable_answers":["مدينة القاهرة","Cairo"]}
{"id":"code-001","category":"code","prompt":"اكتب ناتج print(2+2)","reference":"4","acceptable_answers":["4.0"]}
```

Run against an already available local checkpoint:

```bash
python scripts/evaluate_local.py \
  --checkpoint artifacts/supy-checkpoint \
  --input evaluation/my-cases.jsonl \
  --output reports/local-eval.json
```

The harness reports two separate signals:

- **Accepted-answer rate:** normalized exact match against the reference or
  explicitly curated alternatives. This can accept known valid paraphrases.
- **Reference token F1:** lexical overlap with the primary reference. This is
  a diagnostic only, not a correctness score or semantic judge.

Punctuation, case, whitespace, Arabic/Persian digits, diacritics and tatweel are
normalized. Do not automatically mark a high-overlap answer as correct: lexical
similarity can hide factual contradictions. For open-ended answers, build a
separately validated human-reviewed rubric or judge-based evaluation and report
its agreement with human ratings before using it as a quality metric.

Reports omit prompts and generated answers to reduce accidental disclosure.
Protect benchmark inputs and report files according to their data sensitivity.

Performance reports must include model/tokenizer revisions, quantization,
device, RAM/VRAM, batch size, context length, time-to-first-token, tokens/sec,
and peak memory. No benchmark results are claimed by this protocol.


## Paired model comparison

Run both checkpoints against the **same frozen JSONL test file**, producing one report per checkpoint with the local evaluation harness. Then compare the resulting per-case records:

```bash
python evaluation/compare_reports.py \
  --baseline reports/supy-baseline.json \
  --candidate reports/supy-candidate.json \
  --output reports/supy1-paired-comparison.json
```

The comparison rejects mismatched case IDs or categories and reports paired candidate wins/losses, absolute accuracy deltas, exact McNemar p-values, and per-category results. This is a diagnostic on the supplied test set, not proof of general superiority. Keep a separate untouched final test set and manually review representative wins and regressions.
