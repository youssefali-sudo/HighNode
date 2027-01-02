# Tokenizer evaluation

After training a local tokenizer, evaluate representative UTF-8 samples:

```bash
python scripts/evaluate_tokenizer.py \
  --tokenizer artifacts/tokenizer \
  --input corpus/arabic.txt \
  --input corpus/english-and-code.txt \
  --output reports/tokenizer-quality.json
```

The report measures exact encode/decode round-trip, unknown-token rate,
tokens per character, and per-writing-system fertility using fast-tokenizer
offset mappings. Per-script token counts include tokens whose character span
overlaps that script; a token spanning multiple scripts is counted in each
overlapping script. Use balanced samples rather than one large file per
language.

Include Arabic MSA, Egyptian dialect, diacritics, Latin text, code, and other
target writing systems in the review corpus. A low unknown-token rate or exact
round-trip is not proof of good segmentation, comprehension or model quality.
The evaluator requires a fast tokenizer so character offsets can be audited.
