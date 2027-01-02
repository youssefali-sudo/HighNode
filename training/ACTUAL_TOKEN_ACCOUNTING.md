# Actual training token accounting

The training manifest now distinguishes dataset inventory from tokens actually
presented to training microbatches. The trainer counts non-padding positions
from each training `attention_mask`, counts non-ignored labels, and aggregates
counts across distributed workers at the end of the invocation.

Important interpretation:

- `training_input_tokens_consumed` counts non-padding input positions passed
  through training microbatches during this invocation.
- `training_supervised_tokens_consumed` counts labels other than `-100`.
  For ordinary causal-LM collation this is the non-padding label count; with
  assistant-only loss it is the masked assistant target count.
- Counts include gradient-accumulation microbatches and all distributed ranks.
- A resumed run's count is scoped to the current invocation; it is not silently
  added to prior invocations. Use each run manifest to aggregate resume history.
- These counts are not proof of unique corpus tokens, useful learning, or model
  quality. Repeated epochs and repeated examples count again.
- In streaming mode, pre-training full-dataset token inventory is skipped so
  accounting does not force a complete streaming pass before training.

The counter adds a small synchronization cost because exact per-batch counts
are materialized from device tensors. Benchmark that overhead on target hardware.
