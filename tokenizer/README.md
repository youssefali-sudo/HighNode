# HighNode tokenizer

HighNode n-1 uses a byte-level BPE tokenizer with explicit role tokens for
system, user and assistant messages. Train only from local text files you are
permitted to use:

```bash
python tokenizer/train_tokenizer.py \
  --input corpus/arabic.txt \
  --input corpus/english-and-code.txt \
  --output artifacts/tokenizer \
  --vocab-size 32000
```

The trainer writes a Hugging Face-compatible tokenizer, a HighNode chat
template and `highnode_tokenizer_run.json` with corpus SHA-256 hashes, file
sizes, line counts, requested/actual vocabulary sizes and library versions.
Hashes document the input bytes; they do not prove ownership, consent or
license compatibility.

Run [tokenizer evaluation](EVALUATION.md) after training. The tokenizer
vocabulary must match the model embedding size before training a model.

## Unicode coverage audit

Before tokenizer training, inspect which Unicode writing systems actually
occur in the permitted corpus files:

```bash
python tokenizer/audit_unicode_coverage.py \
  --input corpus/arabic.txt \
  --input corpus/world-languages.txt \
  --output artifacts/unicode-coverage.json
```

The report counts Unicode code points by writing-system hint, records
replacement characters and unexpected control characters, and lists frequent
code points. A script count is not a language count: for example, Latin script
covers many languages. This report does not measure model fluency.
