"""Stream a JSONL corpus into deterministic, checksummed training shards."""
import argparse
import hashlib
import json
import os
from pathlib import Path


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def shard_jsonl(source, output_dir, records_per_shard=100_000):
    source = Path(source)
    output_dir = Path(output_dir)
    if not source.is_file():
        raise FileNotFoundError(source)
    if records_per_shard < 1:
        raise ValueError("records_per_shard_must_be_positive")
    output_dir.mkdir(parents=True, exist_ok=True)
    if any(output_dir.iterdir()):
        raise ValueError("output_directory_must_be_empty")

    shards = []
    total_records = 0
    current = None
    current_path = None
    current_hash = None
    current_bytes = 0
    current_records = 0

    def finish_shard():
        nonlocal current, current_path, current_hash, current_bytes, current_records
        if current is None:
            return
        current.flush()
        os.fsync(current.fileno())
        current.close()
        shards.append({
            "path": current_path.name,
            "records": current_records,
            "bytes": current_bytes,
            "sha256": current_hash.hexdigest(),
        })
        current = current_path = current_hash = None
        current_bytes = current_records = 0

    source_hash = hashlib.sha256()
    try:
        with source.open("rb") as stream:
            for line_number, raw in enumerate(stream, 1):
                source_hash.update(raw)
                if not raw.strip():
                    raise ValueError(f"blank_line:{line_number}")
                try:
                    row = json.loads(raw)
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    raise ValueError(f"invalid_jsonl_line:{line_number}") from exc
                if not isinstance(row, dict) or not isinstance(row.get("messages"), list):
                    raise ValueError(f"invalid_training_record:{line_number}")
                if current is None or current_records >= records_per_shard:
                    finish_shard()
                    current_path = output_dir / f"part-{len(shards):06d}.jsonl"
                    current = current_path.open("wb")
                    current_hash = hashlib.sha256()
                current.write(raw)
                current_hash.update(raw)
                current_bytes += len(raw)
                current_records += 1
                total_records += 1
        finish_shard()
    except Exception:
        if current is not None:
            current.close()
        for item in output_dir.iterdir():
            if item.is_file():
                item.unlink()
        raise

    if total_records == 0:
        raise ValueError("empty_dataset")
    manifest = {
        "format": "highnode_jsonl_shards_v1",
        "source": source.name,
        "source_sha256": source_hash.hexdigest(),
        "total_records": total_records,
        "records_per_shard_limit": records_per_shard,
        "shard_count": len(shards),
        "shards": shards,
        "note": "Sharding and checksums do not establish provenance, licensing, quality, deduplication, or training completion.",
    }
    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--records-per-shard", type=int, default=100_000)
    args = parser.parse_args()
    try:
        report = shard_jsonl(args.input, args.output_dir, args.records_per_shard)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
