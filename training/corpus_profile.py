"""Profile JSONL training corpora before tokenization or training.

Reports composition and text volume only. It does not estimate tokenizer tokens,
validate licensing, or measure model quality.
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from supy_ai.data.validate import validate_record


def _message_chars(messages, role):
    return sum(
        len(message["content"])
        for message in messages
        if message.get("role") == role and isinstance(message.get("content"), str)
    )


def profile_corpora(input_paths):
    dimensions = {
        "language": Counter(),
        "category": Counter(),
        "split": Counter(),
        "source": Counter(),
        "license": Counter(),
    }
    files = []
    totals = Counter()
    for raw_path in input_paths:
        path = Path(raw_path)
        digest = hashlib.sha256()
        records = 0
        user_chars = 0
        assistant_chars = 0
        bytes_count = 0
        with path.open("rb") as stream:
            for line_number, raw in enumerate(stream, 1):
                digest.update(raw)
                bytes_count += len(raw)
                if not raw.strip():
                    raise ValueError(f"blank_record:{path}:{line_number}")
                try:
                    row = json.loads(raw)
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise ValueError(f"invalid_json:{path}:{line_number}") from exc
                errors = validate_record(row)
                if errors:
                    raise ValueError(f"invalid_record:{path}:{line_number}:{','.join(errors)}")
                records += 1
                user_chars += _message_chars(row["messages"], "user")
                assistant_chars += _message_chars(row["messages"], "assistant")
                for dimension in dimensions:
                    value = row.get(dimension)
                    dimensions[dimension][str(value) if value is not None else "unspecified"] += 1
        if records == 0:
            raise ValueError(f"empty_corpus_file:{path}")
        files.append({
            "path": str(path),
            "records": records,
            "bytes": bytes_count,
            "sha256": digest.hexdigest(),
            "user_characters": user_chars,
            "assistant_characters": assistant_chars,
        })
        totals["records"] += records
        totals["bytes"] += bytes_count
        totals["user_characters"] += user_chars
        totals["assistant_characters"] += assistant_chars

    def ordered(counter):
        return {key: counter[key] for key in sorted(counter)}

    return {
        "format": "highnode_corpus_profile_v1",
        "files": files,
        "totals": dict(totals),
        "distributions": {key: ordered(value) for key, value in dimensions.items()},
        "limitations": [
            "Character counts are not tokenizer token counts.",
            "This profile does not establish source rights, consent, privacy clearance, or data quality.",
            "Distribution counts do not measure model capability or training progress.",
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", action="append", required=True, help="JSONL file; repeat for multiple files")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        report = profile_corpora(args.input)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
