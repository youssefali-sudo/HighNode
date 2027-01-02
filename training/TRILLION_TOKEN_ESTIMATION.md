# Measuring the cost of a trillion-token run

Do not use theoretical hardware peak or dataset size as training throughput.
First run a representative end-to-end pilot with the intended model, sequence
length, precision, optimizer, and parallelism. Measure actual non-padding input
tokens consumed by successful training steps over a stable interval.

Then estimate the wall-clock lower bound:

```bash
python -m training.estimate_training_scale \
  --tokens-per-second 100000 \
  --target-tokens 1000000000000 \
  --measured-seconds 60 \
  --measured-tokens 6000000 \
  --output build/audits/trillion-token-estimate.json
```

The sample numbers above are illustrative, not HighNode measurements. The
estimator rejects a supplied sample if its measured rate differs from the
declared rate by more than 5%. It reports continuous runtime and explicitly
excludes evaluation, checkpointing, interruptions, restarts, and failures.

A dataset containing one trillion tokens is not the same as training on one
trillion tokens. The training manifest must record actual tokens consumed by
the optimizer, model/tokenizer hashes, hardware, run identity, and verified
checkpoint. No estimate should be reported as completed training.
