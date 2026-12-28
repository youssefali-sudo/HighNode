"""Helpers for masking non-assistant tokens in chat fine-tuning."""
ROLE_MARKERS = {
    "system": "[SYSTEM]",
    "user": "[USER]",
    "assistant": "[ASSISTANT]",
}


def build_chat_example(messages, eos_token=""):
    parts = []
    assistant_spans = []
    cursor = 0
    for message in messages:
        role = message.get("role")
        content = message.get("content")
        if role not in ROLE_MARKERS or not isinstance(content, str):
            raise ValueError("invalid_chat_message")
        prefix = ROLE_MARKERS[role] + "\n"
        parts.append(prefix)
        cursor += len(prefix)
        parts.append(content)
        if role == "assistant":
            assistant_spans.append((cursor, cursor + len(content)))
        cursor += len(content)
        parts.append("\n")
        cursor += 1
    if eos_token:
        parts.append(eos_token)
        assistant_spans.append((cursor, cursor + len(eos_token)))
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
