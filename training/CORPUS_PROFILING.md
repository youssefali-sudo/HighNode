# Corpus composition profiling

Run this before tokenizer preparation or training to understand what is actually
inside the supplied JSONL files:

```bash
python -m training.corpus_profile \
  --input build/data/train.jsonl \
  --input build/data/validation.jsonl \
  --input build/data/test.jsonl \
  --output build/audits/corpus-profile.json
```

The report records SHA-256, bytes, rows, user/assistant character volume, and
row distributions by language, category, split, source, and license. It validates
each row with the project's shared record validator and rejects malformed,
blank, or empty inputs.

Use the distribution tables to spot gaps and severe imbalance before training.
Character counts are **not token counts**; use
`training.count_corpus_tokens` with the exact tokenizer for token totals.
The profiler does not independently verify licensing, consent, privacy clearance,
data quality, or model capability. Keep rights review and split-leakage audits
as separate mandatory gates.
