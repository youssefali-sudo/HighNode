"""Detect exact and whitespace-normalized conversation leakage across corpus splits.

Uses SQLite for bounded-memory indexing. This is a conservative exact-match check,
not semantic or paraphrase detection.
"""
import argparse
import hashlib
import json
import sqlite3
import unicodedata
from pathlib import Path

from supy_ai.data.validate import validate_record

SPLITS = ("train", "validation", "test")


def canonical_record_id(row):
    messages = []
    for message in row["messages"]:
        content = unicodedata.normalize("NFKC", message["content"])
        content = " ".join(content.split())
        messages.append({"role": message["role"], "content": content})
    payload = json.dumps(
        {"language": row.get("language", "unspecified"), "messages": messages},
        ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def audit_splits(inputs, database_path):
    """Audit mapping of split name to JSONL path; database must be new."""
    if set(inputs) != set(SPLITS):
        raise ValueError("inputs_must_include_train_validation_test")
    paths = {split: Path(inputs[split]).resolve() for split in SPLITS}
    if len(set(paths.values())) != len(SPLITS):
        raise ValueError("each_split_must_use_a_distinct_file")
    for split, path in paths.items():
        if not path.is_file():
            raise FileNotFoundError(f"missing_{split}_file:{path}")

    database = Path(database_path)
    database.parent.mkdir(parents=True, exist_ok=True)
    if database.exists():
        raise FileExistsError(f"audit_database_already_exists:{database}")
    connection = sqlite3.connect(str(database))
    counts = {split: 0 for split in SPLITS}
    invalid = {split: 0 for split in SPLITS}
    within_duplicates = {split: 0 for split in SPLITS}
    overlaps = []
    try:
        connection.execute(
            "CREATE TABLE records (record_id TEXT NOT NULL, split TEXT NOT NULL, "
            "line_number INTEGER NOT NULL, PRIMARY KEY(record_id, split, line_number)) WITHOUT ROWID"
        )
        connection.execute("CREATE INDEX records_by_hash ON records(record_id)")
        for split in SPLITS:
            with paths[split].open("r", encoding="utf-8") as stream:
                for line_number, line in enumerate(stream, 1):
                    try:
                        row = json.loads(line)
                    except (json.JSONDecodeError, UnicodeDecodeError):
                        invalid[split] += 1
                        continue
                    if validate_record(row):
                        invalid[split] += 1
                        continue
                    if row.get("split", split) != split:
                        invalid[split] += 1
                        continue
                    record_id = canonical_record_id(row)
                    prior = connection.execute(
                        "SELECT split, line_number FROM records WHERE record_id=?",
                        (record_id,),
                    ).fetchall()
                    if any(existing_split == split for existing_split, _ in prior):
                        within_duplicates[split] += 1
                    for existing_split, existing_line in prior:
                        if existing_split != split:
                            overlaps.append({
                                "record_id": record_id,
                                "first_split": existing_split,
                                "first_line": existing_line,
                                "duplicate_split": split,
                                "duplicate_line": line_number,
                            })
                    connection.execute(
                        "INSERT INTO records(record_id, split, line_number) VALUES (?, ?, ?)",
                        (record_id, split, line_number),
                    )
                    counts[split] += 1
            connection.commit()
        return {
            "format": "highnode_split_leakage_audit_v1",
            "records": counts,
            "invalid_records": invalid,
            "within_split_duplicates": within_duplicates,
            "cross_split_duplicate_count": len(overlaps),
            "cross_split_duplicates": overlaps[:100],
            "cross_split_examples_truncated": len(overlaps) > 100,
            "normalization": "Unicode NFKC plus whitespace collapse; role and language preserved",
            "note": "Detects exact normalized conversation reuse only; it does not detect paraphrases, near-duplicates, benchmark contamination, or prove source rights or quality.",
        }
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for split in SPLITS:
        parser.add_argument(f"--{split}", required=True, help=f"{split} JSONL path")
    parser.add_argument("--database", required=True, help="new SQLite audit database path")
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        report = audit_splits(
            {"train": args.train, "validation": args.validation, "test": args.test},
            args.database,
        )
    except (OSError, sqlite3.Error, ValueError) as exc:
        parser.error(str(exc))
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(rendered + "\\n", encoding="utf-8")
    print(rendered)
    return int(
        any(report["invalid_records"].values())
        or report["cross_split_duplicate_count"] > 0
    )


if __name__ == "__main__":
    raise SystemExit(main())
