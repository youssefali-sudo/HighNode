# Getting started

Install the project in a Python 3.11+ virtual environment:

    python -m venv .venv
    source .venv/bin/activate
    python -m pip install -e .

Run tests and validate the sample dataset:

    python -m unittest discover -s tests -v
    python scripts/validate_dataset.py --input data/examples/sample.jsonl

Install training dependencies only on a suitable machine:

    python -m pip install -e ".[training]"

Prepare local UTF-8 corpus files only when you have permission to use them.
Train a tokenizer:

    python tokenizer/train_tokenizer.py --input corpus.txt --output artifacts/tokenizer --vocab-size 32000

The tokenizer vocabulary size must match the model embedding size. Build a tiny
random model for a smoke test after matching its config vocabulary to the
trained tokenizer:

    python model/build_model.py --config configs/model/highnode-tiny-smoke.json --output artifacts/model-init

Random initialization is not an assistant model. Train with local model,
tokenizer and validated JSONL paths using training/train.py. No model download
or remote provider fallback is performed.


## Optional local API

The generation endpoint requires a bearer key. Set a strong secret in the
environment before starting the API:

    export HighNode_AI_API_KEY="replace-with-a-long-random-secret"
    export HighNode_AI_CHECKPOINT="./artifacts/highnode-checkpoint"
    uvicorn api.app:app --host 127.0.0.1 --port 8000

Keep the API bound to localhost unless it is placed behind an authenticated,
TLS-enabled gateway with appropriate network controls. The API intentionally
returns an error when no key is configured; it does not expose unauthenticated
generation. Do not commit API keys to Git.


## Free CPU smoke training in GitHub Actions

The repository includes a deliberately tiny synthetic corpus and a manual
GitHub Actions workflow. From the repository's **Actions** tab, choose
**HighNode Tiny Training Smoke** and run it on the \`main\` branch.

The workflow trains a byte-level tokenizer, creates a tiny randomly initialized
Transformer, performs one short CPU training run with a validation split,
loads the resulting checkpoint through the local-only runtime, and runs the
evaluation harness. It uploads the resulting checkpoint and reports as an
artifact labelled **not for production**.

This verifies the end-to-end engineering path only. It does not train the
1.5B–3B target, establish assistant quality, or demonstrate DeepSeek parity.
