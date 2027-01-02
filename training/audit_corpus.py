"""Disk-backed, bounded-memory audit for very large HighNode JSONL corpora."""
import argparse
import hashlib
import json
import sqlite3
from collections import Counter
from pathlib import Path

from supy_ai.data.validate import validate_record


def canonical_record_id(row):
    payload = json.dumps(
        {"language": row.get("language", ""), "messages": row["messages"]},
        ensure_ascii=False, sort_keys=True, separators=(",", ":"),
    ).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def audit_jsonl(input_path, database_path, expected_split=None):
    """Scan one JSONL file; keep only unique hashes on disk, not in RAM."""
    input_path = Path(input_path)
    database_path = Path(database_path)
    database_path.parent.mkdir(parents=True, exist_ok=True)
    if database_path.resolve() == input_path.resolve():
        raise ValueError("database_path_must_differ_from_input")
    if database_path.exists():
        raise FileExistsError(f"audit_database_already_exists:{database_path}")
    digest = hashlib.sha256()
    records = invalid = duplicates = 0
    languages, licenses, sources, splits = Counter(), Counter(), Counter(), Counter()
    connection = sqlite3.connect(str(database_path))
    try:
        connection.execute(
            "CREATE TABLE seen (record_id TEXT PRIMARY KEY, first_line INTEGER NOT NULL) WITHOUT ROWID"
        )
        with input_path.open("rb") as stream:
            for line_number, raw in enumerate(stream, 1):
                digest.update(raw)
                if not raw.strip():
                    invalid += 1
                    continue
                try:
                    row = json.loads(raw)
                except (UnicodeDecodeError, json.JSONDecodeError):
                    invalid += 1
                    continue
                errors = validate_record(row)
                if errors:
                    invalid += 1
                    continue
                declared = row.get("split", expected_split or "unspecified")
                if expected_split and declared != expected_split:
                    invalid += 1
                    continue
                record_id = canonical_record_id(row)
                cursor = connection.execute(
                    "INSERT OR IGNORE INTO seen(record_id, first_line) VALUES (?, ?)",
                    (record_id, line_number),
                )
                if cursor.rowcount == 0:
                    duplicates += 1
                records += 1
                languages[row.get("language", "unspecified")] += 1
                licenses[row["license"]] += 1
                sources[row["source"]] += 1
                splits[declared] += 1
                if records % 10000 == 0:
                    connection.commit()
        connection.commit()
        unique = connection.execute("SELECT COUNT(*) FROM seen").fetchone()[0]
        return {
            "format": "highnode_corpus_audit_v1",
            "input": input_path.name,
            "input_sha256": digest.hexdigest(),
            "file_bytes": input_path.stat().st_size,
            "valid_records": records,
            "invalid_records": invalid,
            "unique_records": unique,
            "duplicate_records": duplicates,
            "languages": dict(sorted(languages.items())),
            "licenses": dict(sorted(licenses.items())),
            "sources": dict(sorted(sources.items())),
            "splits": dict(sorted(splits.items())),
            "dedup_database": str(database_path),
            "note": "Disk-backed exact-record deduplication. A clean audit does not establish source authenticity, license compliance, data quality, or model capability.",
        }
    finally:
        connection.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--database", required=True)
    parser.add_argument("--expected-split", choices=("train", "validation", "test"))
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        report = audit_jsonl(args.input, args.database, args.expected_split)
    except (OSError, sqlite3.Error, ValueError) as exc:
        parser.error(str(exc))
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered + "\\n", encoding="utf-8")
    print(rendered)
    return 1 if report["invalid_records"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
