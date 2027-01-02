"""Count exact tokenizer input tokens from a JSONL corpus without loading it all into RAM."""
import argparse
import hashlib
import json
from pathlib import Path

from supy_ai.data.validate import validate_record
from training.assistant_mask import build_chat_example


def count_jsonl(path, tokenizer, max_length=None):
    if max_length is not None and max_length < 1:
        raise ValueError("max_length_must_be_positive")
    path = Path(path)
    digest = hashlib.sha256()
    records = raw_tokens = training_tokens = 0
    with path.open("rb") as stream:
        for line_number, raw in enumerate(stream, 1):
            digest.update(raw)
            if not raw.strip():
                raise ValueError(f"blank_line:{line_number}")
            try:
                row = json.loads(raw)
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ValueError(f"invalid_json:{line_number}") from exc
            errors = validate_record(row)
            if errors:
                raise ValueError(f"invalid_record:{line_number}:{','.join(errors)}")
            rendered = build_chat_example(row["messages"], tokenizer.eos_token or "")
            encoded = tokenizer(rendered["text"], truncation=False)
            full_count = len(encoded["input_ids"])
            if max_length is None:
                used_count = full_count
            else:
                truncated = tokenizer(
                    rendered["text"], truncation=True, max_length=max_length
                )
                used_count = len(truncated["input_ids"])
            records += 1
            raw_tokens += full_count
            training_tokens += used_count
    if records == 0:
        raise ValueError("empty_dataset")
    return {
        "format": "highnode_exact_token_count_v1",
        "input": path.name,
        "input_sha256": digest.hexdigest(),
        "records": records,
        "tokenizer_class": type(tokenizer).__name__,
        "max_length": max_length,
        "untruncated_input_tokens": raw_tokens,
        "post_truncation_input_tokens": training_tokens,
        "note": "Counts use this local tokenizer and HighNode chat renderer; these are dataset token counts, not tokens processed by an optimizer or a training run.",
    }


def count_files(paths, tokenizer, max_length=None):
    per_file = [count_jsonl(path, tokenizer, max_length) for path in paths]
    if not per_file:
        raise ValueError("no_input_files")
    return {
        "format": "highnode_exact_token_count_multi_file_v1",
        "file_count": len(per_file),
        "records": sum(item["records"] for item in per_file),
        "untruncated_input_tokens": sum(item["untruncated_input_tokens"] for item in per_file),
        "post_truncation_input_tokens": sum(item["post_truncation_input_tokens"] for item in per_file),
        "max_length": max_length,
        "files": per_file,
        "note": "Counts use the local tokenizer and HighNode chat renderer. They describe corpus tokens, not tokens processed by an optimizer or training run.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", action="append", help="JSONL input; repeat for multiple files")
    source.add_argument("--shard-manifest", help="Verified training shard manifest")
    parser.add_argument("--tokenizer", required=True, help="Local tokenizer directory; no downloads")
    parser.add_argument("--max-length", type=int)
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        from transformers import AutoTokenizer
        tokenizer = AutoTokenizer.from_pretrained(args.tokenizer, local_files_only=True)
        if args.shard_manifest:
            from training.shards import load_shard_manifest
            shard_info = load_shard_manifest(args.shard_manifest, expected_split="train")
            paths = shard_info["paths"]
        else:
            paths = args.input
        report = count_files(paths, tokenizer, args.max_length)
        report["tokenizer_class"] = type(tokenizer).__name__
        if args.shard_manifest:
            report["shard_manifest"] = str(args.shard_manifest)
    except (OSError, ValueError, ImportError) as exc:
        parser.error(str(exc))
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered + "\\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
