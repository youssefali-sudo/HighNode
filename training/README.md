# Local training

Training is local-input-only: model and tokenizer paths must already exist.
The tiny CPU smoke workflow validates the end-to-end mechanics; it is not a
quality benchmark and its synthetic corpus is not suitable for real training.

Before a real run, prepare licensed data and run the preflight:

```bash
python scripts/prepare_dataset.py --input corpus/approved.jsonl --output-dir build/data --approved-license CC0-1.0
python -m training.readiness --model-config configs/model/supy-base.json --train-file build/data/train.jsonl --validation-file build/data/validation.jsonl --min-parameters 1500000000 --max-parameters 3000000000
```

Then train using the local model and tokenizer artifacts:

```bash
python training/train.py --model artifacts/model-init --tokenizer artifacts/tokenizer --train-file build/data/train.jsonl --validation-file build/data/validation.jsonl --output artifacts/supy-checkpoint --epochs 1 --batch-size 1 --gradient-accumulation-steps 8 --max-length 1024 --seed 42
```

The preflight checks JSONL schema, expected split labels, exact content
overlap between training and validation, file hashes and parameter count.
It cannot establish dataset legality, representativeness or quality. A
passing report is not evidence of training or model capability.
