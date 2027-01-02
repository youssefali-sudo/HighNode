"""Helpers for masking non-assistant tokens in HighNode chat fine-tuning."""
ROLE_MARKERS = {
    "system": "[SYSTEM]",
    "user": "[USER]",
    "assistant": "[ASSISTANT]",
}


def build_chat_example(messages, eos_token=""):
    """Render the canonical HighNode chat wire format and mark assistant targets."""
    if not isinstance(messages, list) or not messages:
        raise ValueError("messages_must_be_nonempty_list")
    parts = []
    assistant_spans = []
    cursor = 0
    for message in messages:
        if not isinstance(message, dict):
            raise ValueError("invalid_chat_message")
        role = message.get("role")
        content = message.get("content")
        if role not in ROLE_MARKERS or not isinstance(content, str) or not content.strip():
            raise ValueError("invalid_chat_message")
        prefix = ROLE_MARKERS[role] + "\n"
        parts.append(prefix)
        cursor += len(prefix)
        parts.append(content)
        cursor += len(content)
        if role == "assistant" and eos_token:
            parts.append(eos_token)
            assistant_spans.append((cursor - len(content), cursor + len(eos_token)))
            cursor += len(eos_token)
        elif role == "assistant":
            assistant_spans.append((cursor - len(content), cursor))
        parts.append("\n")
        cursor += 1
    if not assistant_spans:
        raise ValueError("conversation_has_no_assistant_response")
    return {"text": "".join(parts), "assistant_spans": assistant_spans}


def assistant_token_labels(input_ids, offsets, assistant_spans):
    if len(input_ids) != len(offsets):
        raise ValueError("token_offset_length_mismatch")
    labels = []
    for token_id, (start, end) in zip(input_ids, offsets):
        is_assistant = end > start and any(
            start < span_end and end > span_start
            for span_start, span_end in assistant_spans
        )
        labels.append(token_id if is_assistant else -100)
    if not any(label != -100 for label in labels):
        raise ValueError("example_has_no_assistant_target_tokens")
    return labels


def summarize_supervised_targets(dataset):
    """Report supervised assistant-token coverage and reject empty targets."""
    examples = 0
    total_tokens = 0
    supervised_tokens = 0
    zero_target_examples = 0
    for row in dataset:
        labels = row.get("labels")
        input_ids = row.get("input_ids")
        if not isinstance(labels, (list, tuple)) or not isinstance(input_ids, (list, tuple)):
            raise ValueError("training_row_missing_token_labels")
        if len(labels) != len(input_ids):
            raise ValueError("training_label_length_mismatch")
        count = sum(label != -100 for label in labels)
        examples += 1
        total_tokens += len(input_ids)
        supervised_tokens += count
        zero_target_examples += int(count == 0)
    if not examples:
        raise ValueError("empty_tokenized_dataset")
    if zero_target_examples:
        raise ValueError(f"examples_without_assistant_targets:{zero_target_examples}")
    return {
        "examples": examples,
        "input_tokens": total_tokens,
        "assistant_target_tokens": supervised_tokens,
        "assistant_target_token_rate": supervised_tokens / total_tokens if total_tokens else 0.0,
        "zero_target_examples": zero_target_examples,
    }
