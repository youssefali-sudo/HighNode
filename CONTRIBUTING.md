# Contributing to HighNode

Keep model, data, tokenizer and runtime changes independently reviewable.
Add tests for behavior and security boundaries. Never commit secrets, personal
data, private conversations, raw scraped corpora or model weights.

Dataset contributions must include source, collection date, license, language
coverage, filtering steps and known limitations. Public availability is not
permission to train on a work.

Run the project checks before proposing changes:
- python -m compileall -q supy_ai scripts inference api
- python -m unittest discover -s tests -v
- python scripts/validate_dataset.py --input data/examples/sample.jsonl

No trained model is implied by the engineering scaffolding.
