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
