"""Deterministic token accounting for prepared HighNode datasets."""
import hashlib
import json


def count_dataset_tokens(dataset, split_name):
    """Count post-truncation input and supervised tokens without retaining rows."""
    if not isinstance(split_name, str) or not split_name:
        raise ValueError("split_name_required")
    examples = 0
    input_tokens = 0
    supervised_tokens = 0
    has_labels = False
    row_digest = hashlib.sha256()
    for index, row in enumerate(dataset):
        input_ids = row.get("input_ids")
        if not isinstance(input_ids, (list, tuple)):
            raise ValueError(f"missing_input_ids:{index}")
        labels = row.get("labels")
        if labels is not None and (
            not isinstance(labels, (list, tuple)) or len(labels) != len(input_ids)
        ):
            raise ValueError(f"invalid_labels:{index}")
        examples += 1
        input_tokens += len(input_ids)
        if labels is not None:
            has_labels = True
            supervised_tokens += sum(token != -100 for token in labels)
        canonical = json.dumps(
            {"input_ids": list(input_ids), "labels": list(labels) if labels is not None else None},
            separators=(",", ":"), sort_keys=True,
        ).encode("utf-8")
        row_digest.update(len(canonical).to_bytes(8, "big"))
        row_digest.update(canonical)
    if examples == 0:
        raise ValueError(f"empty_tokenized_split:{split_name}")
    return {
        "split": split_name,
        "examples": examples,
        "input_tokens_after_truncation": input_tokens,
        "supervised_tokens": supervised_tokens if has_labels else None,
        "row_fingerprint_sha256": row_digest.hexdigest(),
    }
