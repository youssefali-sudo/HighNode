"""Build a rights-gated, checksummed catalog of approved JSONL corpus sources."""
import argparse
import hashlib
import json
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

from supy_ai.data.validate import validate_record

REQUIRED = {
    "source_id", "name", "url", "license", "rights_reviewed",
    "training_allowed", "retrieved_at", "path", "language", "domain", "split",
    "rights_basis", "consent_status", "privacy_reviewed", "allowed_purposes",
    "redistribution_allowed",
}


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _validate_metadata(source, index):
    missing = REQUIRED - set(source)
    if missing:
        raise ValueError(f"source_{index}_missing_fields:{','.join(sorted(missing))}")
    if not all(isinstance(source[key], str) and source[key].strip() for key in (
        "source_id", "name", "url", "license", "retrieved_at", "path", "language", "domain"
    )):
        raise ValueError(f"source_{index}_invalid_text_metadata")
    parsed = urlparse(source["url"])
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"source_{index}_url_must_be_https")
    if source["license"].strip().lower() in {"unknown", "unspecified", "n/a", "none"}:
        raise ValueError(f"source_{index}_license_not_verified")
    if source["rights_reviewed"] is not True or source["training_allowed"] is not True:
        raise ValueError(f"source_{index}_rights_gate_not_approved")
    if not isinstance(source["rights_basis"], str) or source["rights_basis"] not in {
        "original_synthetic", "public_domain", "permissive_license",
        "explicit_permission", "user_provided_permission",
    }:
        raise ValueError(f"source_{index}_invalid_rights_basis")
    if not isinstance(source["consent_status"], str) or source["consent_status"] not in {
        "not_applicable", "explicit_consent", "public_domain_or_license_basis",
    }:
        raise ValueError(f"source_{index}_invalid_consent_status")
    if source["privacy_reviewed"] is not True:
        raise ValueError(f"source_{index}_privacy_review_required")
    if type(source["redistribution_allowed"]) is not bool:
        raise ValueError(f"source_{index}_invalid_redistribution_flag")
    purposes = source["allowed_purposes"]
    if (
        not isinstance(purposes, list) or not purposes
        or any(not isinstance(item, str) or item not in {"training", "evaluation", "research", "redistribution"} for item in purposes)
        or len(set(purposes)) != len(purposes)
        or "training" not in purposes
    ):
        raise ValueError(f"source_{index}_training_purpose_not_explicitly_allowed")
    if source["redistribution_allowed"] and "redistribution" not in purposes:
        raise ValueError(f"source_{index}_redistribution_purpose_mismatch")
    if source["split"] not in {"train", "validation", "test"}:
        raise ValueError(f"source_{index}_invalid_split")
    try:
        timestamp = datetime.fromisoformat(source["retrieved_at"].replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError(f"source_{index}_invalid_retrieved_at") from exc
    if timestamp.tzinfo is None:
        raise ValueError(f"source_{index}_retrieved_at_requires_timezone")
    if set(source) - REQUIRED - {"expected_sha256"}:
        raise ValueError(f"source_{index}_unknown_fields")
    expected = source.get("expected_sha256")
    if expected is not None and (
        not isinstance(expected, str) or len(expected) != 64
        or any(char not in "0123456789abcdef" for char in expected.lower())
    ):
        raise ValueError(f"source_{index}_invalid_expected_sha256")


def build_catalog(registry_path, output_path):
    registry_path = Path(registry_path).resolve()
    base = registry_path.parent
    data = json.loads(registry_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("format") != "highnode_source_registry_v1":
        raise ValueError("unsupported_source_registry_format")
    sources = data.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ValueError("registry_sources_must_be_nonempty")
    seen = set()
    entries = []
    for index, source in enumerate(sources, 1):
        if not isinstance(source, dict):
            raise ValueError(f"source_{index}_must_be_object")
        _validate_metadata(source, index)
        if source["source_id"] in seen:
            raise ValueError(f"duplicate_source_id:{source['source_id']}")
        seen.add(source["source_id"])
        path = (base / source["path"]).resolve()
        if not path.is_relative_to(base):
            raise ValueError(f"source_{index}_path_escapes_registry_directory")
        if not path.is_file():
            raise FileNotFoundError(path)
        digest = hashlib.sha256()
        records = 0
        with path.open("rb") as stream:
            for line_number, raw in enumerate(stream, 1):
                digest.update(raw)
                if not raw.strip():
                    raise ValueError(f"blank_record:{source['source_id']}:{line_number}")
                try:
                    row = json.loads(raw)
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise ValueError(f"invalid_json:{source['source_id']}:{line_number}") from exc
                errors = validate_record(row)
                if errors:
                    raise ValueError(f"invalid_record:{source['source_id']}:{line_number}:{','.join(errors)}")
                if row["source"] != source["source_id"]:
                    raise ValueError(f"record_source_mismatch:{source['source_id']}:{line_number}")
                if row["license"] != source["license"]:
                    raise ValueError(f"record_license_mismatch:{source['source_id']}:{line_number}")
                if row.get("split", source["split"]) != source["split"]:
                    raise ValueError(f"record_split_mismatch:{source['source_id']}:{line_number}")
                allowed_languages = {item.strip() for item in source["language"].split(",")}
                if row.get("language", source["language"]) not in allowed_languages:
                    raise ValueError(f"record_language_mismatch:{source['source_id']}:{line_number}")
                records += 1
        actual_hash = digest.hexdigest()
        expected_hash = source.get("expected_sha256")
        if expected_hash and actual_hash != expected_hash.lower():
            raise ValueError(f"source_checksum_mismatch:{source['source_id']}")
        if records == 0:
            raise ValueError(f"empty_source:{source['source_id']}")
        entries.append({
            "source_id": source["source_id"],
            "name": source["name"],
            "url": source["url"],
            "license": source["license"],
            "rights_reviewed": True,
            "training_allowed": True,
            "rights_basis": source["rights_basis"],
            "consent_status": source["consent_status"],
            "privacy_reviewed": True,
            "allowed_purposes": source["allowed_purposes"],
            "redistribution_allowed": source["redistribution_allowed"],
            "retrieved_at": source["retrieved_at"],
            "path": source["path"],
            "sha256": actual_hash,
            "bytes": path.stat().st_size,
            "records": records,
            "language": source["language"],
            "domain": source["domain"],
            "split": source["split"],
        })
    entries.sort(key=lambda item: item["source_id"])
    output = {
        "format": "highnode_corpus_catalog_v1",
        "registry": registry_path.name,
        "source_count": len(entries),
        "record_count": sum(item["records"] for item in entries),
        "sources": entries,
        "note": "Catalog integrity and declared rights review are recorded assertions, not independent legal verification or proof of data quality.",
    }
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", required=True, help="JSON registry; source paths are relative to this file")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        report = build_catalog(args.registry, args.output)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
