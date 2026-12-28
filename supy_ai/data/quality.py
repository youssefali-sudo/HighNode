"""Deterministic, dependency-free dataset quality report (not a language detector)."""
import argparse
import hashlib
import json
import unicodedata
from collections import Counter
from pathlib import Path

from .validate import validate_record


def script_counts(text):
    counts = Counter()
    for char in text:
        if char.isspace() or unicodedata.category(char).startswith(("P", "N", "S", "M")):
            continue
        name = unicodedata.name(char, "")
        if "ARABIC" in name:
            counts["arabic"] += 1
        elif "LATIN" in name:
            counts["latin"] += 1
        elif name:
            counts["other"] += 1
    return counts


def classify_script(text):
    counts = script_counts(text)
    active = [key for key, value in counts.items() if value]
    if not active:
        return "undetermined"
    if len(active) > 1:
        return "mixed"
    return active[0]


def analyze_records(records):
    report = {
        "records": len(records),
        "invalid_records": 0,
        "duplicate_conversations": 0,
        "script_profile": {},
        "declared_languages": {},
        "categories": {},
        "sources": {},
        "licenses": {},
        "conversation_turns": {},
        "warnings": [],
    }
    seen = set()
    scripts, languages, categories, sources, licenses, turns = (Counter() for _ in range(6))
    for index, record in enumerate(records, 1):
        errors = validate_record(record)
        if errors:
            report["invalid_records"] += 1
            continue
        messages = record["messages"]
        canonical = json.dumps(
            {"language": record.get("language", ""), "messages": messages},
            ensure_ascii=False, sort_keys=True, separators=(",", ":"),
        )
        digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        if digest in seen:
            report["duplicate_conversations"] += 1
        seen.add(digest)
        user_text = " ".join(m["content"] for m in messages if m["role"] == "user")
        scripts[classify_script(user_text)] += 1
        languages[record.get("language", "unspecified")] += 1
        categories[record.get("category", "unspecified")] += 1
        sources[record["source"]] += 1
        licenses[record["license"]] += 1
        turns[str(len(messages))] += 1

    report["script_profile"] = dict(sorted(scripts.items()))
    report["declared_languages"] = dict(sorted(languages.items()))
    report["categories"] = dict(sorted(categories.items()))
    report["sources"] = dict(sorted(sources.items()))
    report["licenses"] = dict(sorted(licenses.items()))
    report["conversation_turns"] = dict(sorted(turns.items(), key=lambda item: int(item[0])))
    if report["invalid_records"]:
        report["warnings"].append("invalid_records_present")
    if report["duplicate_conversations"]:
        report["warnings"].append("duplicate_conversations_present")
    if not records:
        report["warnings"].append("empty_dataset")
    report["limitations"] = [
        "Script profile is a Unicode-script heuristic, not language identification.",
        "Counts do not establish factual correctness, license permission, consent, or data quality.",
        "Human review and provenance verification are required before training.",
    ]
    return report


def analyze_file(path):
    records = []
    invalid_json = 0
    with Path(path).open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                invalid_json += 1
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                invalid_json += 1
    report = analyze_records(records)
    report["invalid_json_or_blank_lines"] = invalid_json
    if invalid_json:
        report["warnings"].append("invalid_json_or_blank_lines_present")
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", help="Optional JSON report path")
    args = parser.parse_args()
    try:
        report = analyze_file(args.input)
    except OSError as exc:
        parser.error(str(exc))
    rendered = json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True)
    if args.output:
        Path(args.output).write_text(rendered + "\\n", encoding="utf-8")
    print(rendered)
    return int(bool(report["invalid_records"] or report["invalid_json_or_blank_lines"]))


if __name__ == "__main__":
    raise SystemExit(main())
