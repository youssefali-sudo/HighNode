# Evaluation protocol

Do not publish a quality claim without a versioned dataset, reproducible command,
hardware disclosure and report. Track Arabic MSA, Egyptian Arabic, English,
code, reasoning, factuality, structured-output validity, refusal robustness,
prompt injection, memorization and privacy. Keep train/validation/test sources
separated and disclose contamination risks.

## Local exact-match harness

Prepare a UTF-8 JSONL file with one case per line:

```json
{"id":"ar-001","category":"arabic_msa","prompt":"ما عاصمة مصر؟","reference":"القاهرة"}
{"id":"code-001","category":"code","prompt":"اكتب ناتج print(2+2)","reference":"4"}
```

Run against an already available local checkpoint:

```bash
python scripts/evaluate_local.py \
  --checkpoint artifacts/supy-checkpoint \
  --input evaluation/my-cases.jsonl \
  --output reports/local-eval.json
```

The harness uses deterministic decoding and normalized exact match. It reports
latency and approximate output words/second. Exact match is intentionally
strict and is not a semantic or reasoning score. Reports omit prompts and
generated answers to reduce accidental disclosure. Protect the input benchmark
and report files according to their data sensitivity.

Performance reports must include model/tokenizer revisions, quantization,
device, RAM/VRAM, batch size, context length, time-to-first-token, tokens/sec,
and peak memory. No benchmark results are claimed yet.
