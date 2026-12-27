"""Prepare a reproducible, deduplicated dataset from approved local JSONL files.

This tool never downloads data. License approval is an explicit caller decision.
"""
import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from .validate import validate_record

SPLITS = ("train", "validation", "test")


def _canonical_messages(record):
    payload = {"language": record.get("language", ""), "messages": record["messages"]}
    return json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _stable_split(digest):
    bucket = int(digest[:16], 16) / float(16**16)
    if bucket < 0.90:
        return "train"
    if bucket < 0.95:
        return "validation"
    return "test"


def prepare_dataset(input_paths, output_dir, approved_licenses):
    approved = {item.strip() for item in approved_licenses if item.strip()}
    if not approved:
        raise ValueError("at_least_one_approved_license_required")

    unique = {}
    input_count = 0
    duplicates = 0
    license_counts = Counter()
    source_counts = Counter()

    for raw_path in sorted(map(Path, input_paths), key=lambda p: str(p)):
        with raw_path.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                if not line.strip():
                    raise ValueError(f"{raw_path}:{line_number}:blank_line")
                try:
                    record = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"{raw_path}:{line_number}:invalid_json") from exc
                errors = validate_record(record)
                if errors:
                    raise ValueError(f"{raw_path}:{line_number}:" + ",".join(errors))
                if record["license"] not in approved:
                    raise ValueError(
                        f"{raw_path}:{line_number}:license_not_approved:{record['license']}"
                    )
                input_count += 1
                key = hashlib.sha256(_canonical_messages(record).encode("utf-8")).hexdigest()
                if key in unique:
                    duplicates += 1
                    continue
                clean = dict(record)
                clean["split"] = _stable_split(key)
                unique[key] = clean
                license_counts[clean["license"]] += 1
                source_counts[clean["source"]] += 1

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    handles = {}
    try:
        for split in SPLITS:
            handles[split] = (destination / f"{split}.jsonl").open("w", encoding="utf-8")
        for key in sorted(unique):
            record = unique[key]
            handles[record["split"]].write(
                json.dumps(record, ensure_ascii=False, sort_keys=True) + "\\n"
            )
    finally:
        for handle in handles.values():
            handle.close()

    counts = Counter(record["split"] for record in unique.values())
    manifest = {
        "format_version": 1,
        "method": "sha256-content-bucket-v1",
        "input_records": input_count,
        "unique_records": len(unique),
        "duplicates_removed": duplicates,
        "split_counts": {split: counts[split] for split in SPLITS},
        "approved_licenses": sorted(approved),
        "unique_license_counts": dict(sorted(license_counts.items())),
        "unique_source_counts": dict(sorted(source_counts.items())),
        "note": "License allow-list is supplied by the operator; this manifest is not legal advice.",
    }
    (destination / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2, sort_keys=True) + "\\n",
        encoding="utf-8",
    )
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", action="append", required=True, help="Local JSONL input; repeatable")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument(
        "--approved-license", action="append", required=True,
        help="Exact license identifier approved for this run; repeat for multiple licenses",
    )
    args = parser.parse_args()
    try:
        manifest = prepare_dataset(args.input, args.output_dir, args.approved_license)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
