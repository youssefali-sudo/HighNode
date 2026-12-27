# Training

The training entry point loads local model, tokenizer and JSONL paths only.
It validates every input against the SUPY conversation schema before training.
If a split field is present, training data must be marked \`train\` and validation
data must be marked \`validation\`.

Example:

\`\`\`bash
python training/train.py \\
  --model artifacts/model-init \\
  --tokenizer artifacts/tokenizer \\
  --train-file build/dataset/train.jsonl \\
  --validation-file build/dataset/validation.jsonl \\
  --output artifacts/supy-checkpoint \\
  --epochs 1 --seed 42
\`\`\`

The run records input SHA-256 hashes, row counts, software versions and training
hyperparameters in \`supy_training_run.json\`. This supports traceability but
does not establish reproducibility across different hardware or kernels.

The included tiny config is for smoke tests, not useful assistant quality.
Record hardware, dataset revision, tokenizer revision, optimizer, schedule and
evaluation for every real run. Never train on data without verified permission.
