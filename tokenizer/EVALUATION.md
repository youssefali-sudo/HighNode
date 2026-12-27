# Tokenizer evaluation

After training a local tokenizer, evaluate representative UTF-8 samples:

\`\`\`bash
python scripts/evaluate_tokenizer.py \\
  --tokenizer artifacts/tokenizer \\
  --input corpus/arabic.txt \\
  --input corpus/english-and-code.txt \\
  --output reports/tokenizer-quality.json
\`\`\`

The report measures exact encode/decode round-trip, unknown-token rate,
tokens per character and Arabic/Latin sample coverage. It deliberately omits
the source text. Include dialect, Unicode normalization and code samples in
the review corpus. A low unknown-token rate or exact round-trip is not proof
of good segmentation, comprehension or model quality.
