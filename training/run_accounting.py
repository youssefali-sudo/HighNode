"""Count tokens actually presented to training forward/backward steps."""
from dataclasses import dataclass


def _scalar_sum(value):
    if hasattr(value, "sum") and not isinstance(value, (list, tuple)):
        total = value.sum()
        return int(total.item() if hasattr(total, "item") else total)
    if isinstance(value, (list, tuple)):
        return sum(_scalar_sum(item) if isinstance(item, (list, tuple)) else int(item) for item in value)
    return int(value)


@dataclass
class TrainingTokenCounter:
    """Counts unmasked input and non-ignored label tokens in train microbatches."""

    input_tokens: int = 0
    supervised_tokens: int = 0
    microbatches: int = 0

    def record(self, inputs):
        if not hasattr(inputs, "get"):
            raise TypeError("training_batch_must_support_mapping_access")
        attention_mask = inputs.get("attention_mask")
        if attention_mask is None:
            raise ValueError("attention_mask_required_for_exact_training_token_count")
        labels = inputs.get("labels")
        if labels is None:
            raise ValueError("labels_required_for_training_token_accounting")
        self.input_tokens += _scalar_sum(attention_mask)
        if hasattr(labels, "sum") and not isinstance(labels, (list, tuple)):
            supervised = (labels != -100)
            self.supervised_tokens += _scalar_sum(supervised)
        else:
            self.supervised_tokens += sum(
                token != -100
                for row in labels
                for token in (row if isinstance(row, (list, tuple)) else [row])
            )
        self.microbatches += 1

    def distributed_totals(self, torch):
        values = torch.tensor(
            [self.input_tokens, self.supervised_tokens, self.microbatches],
            dtype=torch.int64,
            device=(
                "cuda" if torch.distributed.is_available()
                and torch.distributed.is_initialized()
                and torch.distributed.get_backend() == "nccl"
                else "cpu"
            ),
        )
        if torch.distributed.is_available() and torch.distributed.is_initialized():
            torch.distributed.all_reduce(values, op=torch.distributed.ReduceOp.SUM)
        totals = [int(value) for value in values.cpu().tolist()]
        return {
            "training_input_tokens_consumed": totals[0],
            "training_supervised_tokens_consumed": totals[1],
            "training_microbatches": totals[2],
            "count_scope": "this_training_invocation_across_all_distributed_workers",
        }
