"""Strict local JSONL dataset validator."""
import argparse
import json
from pathlib import Path

ROLES = {"system", "user", "assistant"}
CATEGORIES = {"arithmetic", "boolean_logic", "string_transform", "python_output"}


def validate_record(row):
    errors = []
    if not isinstance(row, dict):
        return ["record_not_object"]
    required = {"messages", "source", "license"}
    if not required.issubset(row):
        errors.append("missing_required_fields")
    if set(row) - required - {"language", "split", "category", "task_id"}:
        errors.append("unknown_fields")
    for key in ("source", "license"):
        if key in row and (not isinstance(row[key], str) or not row[key].strip()):
            errors.append("invalid_" + key)
    if "split" in row and (not isinstance(row["split"], str) or row["split"] not in {"train", "validation", "test"}):
        errors.append("invalid_split")
    if "language" in row and (not isinstance(row["language"], str) or not row["language"].strip()):
        errors.append("invalid_language")
    if "category" in row and (not isinstance(row["category"], str) or row["category"] not in CATEGORIES):
        errors.append("invalid_category")
    if "task_id" in row and (not isinstance(row["task_id"], str) or not row["task_id"].strip()):
        errors.append("invalid_task_id")
    messages = row.get("messages")
    if not isinstance(messages, list) or len(messages) < 2:
        errors.append("messages_must_contain_at_least_two_items")
    else:
        for index, message in enumerate(messages):
            if not isinstance(message, dict) or set(message) != {"role", "content"}:
                errors.append(f"invalid_message_shape_{index}")
                continue
            if not isinstance(message["role"], str) or message["role"] not in ROLES:
                errors.append(f"invalid_role_{index}")
            if not isinstance(message["content"], str) or not message["content"].strip():
                errors.append(f"empty_or_invalid_content_{index}")
            elif len(message["content"]) > 100000:
                errors.append(f"content_too_long_{index}")
        if not any(isinstance(message, dict) and message.get("role") == "user" for message in messages):
            errors.append("missing_user_message")
        if not any(isinstance(message, dict) and message.get("role") == "assistant" for message in messages):
            errors.append("missing_assistant_message")
    return errors


def validate_file(path):
    failures = []
    count = 0
    with Path(path).open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                failures.append({"line": line_number, "errors": ["blank_line"]})
                continue
            count += 1
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                failures.append({"line": line_number, "errors": ["invalid_json"]})
                continue
            errors = validate_record(row)
            if errors:
                failures.append({"line": line_number, "errors": errors})
    return count, failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    args = parser.parse_args()
    try:
        count, failures = validate_file(args.input)
    except OSError as exc:
        parser.error(str(exc))
    print(json.dumps({"records": count, "invalid_records": len(failures), "failures": failures}, ensure_ascii=False, indent=2))
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
