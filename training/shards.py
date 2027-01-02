"""Validate a HighNode JSONL shard manifest before training."""
import hashlib
import json
from pathlib import Path


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_shard_manifest(manifest_path, expected_split=None):
    manifest_path = Path(manifest_path).resolve()
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("format") != "highnode_jsonl_shards_v1":
        raise ValueError("unsupported_shard_manifest")
    shards = manifest.get("shards")
    if not isinstance(shards, list) or not shards:
        raise ValueError("manifest_shards_must_be_nonempty")
    if manifest.get("shard_count") != len(shards):
        raise ValueError("manifest_shard_count_mismatch")
    paths = []
    total = 0
    seen = set()
    for index, item in enumerate(shards):
        if not isinstance(item, dict):
            raise ValueError(f"invalid_shard_entry:{index}")
        name = item.get("path")
        if not isinstance(name, str) or not name or Path(name).name != name or name in seen:
            raise ValueError(f"invalid_shard_path:{index}")
        seen.add(name)
        path = (manifest_path.parent / name).resolve()
        if path.parent != manifest_path.parent:
            raise ValueError(f"shard_path_escape:{index}")
        if not path.is_file():
            raise ValueError(f"missing_shard:{name}")
        actual_hash = sha256_file(path)
        if actual_hash != item.get("sha256"):
            raise ValueError(f"shard_checksum_mismatch:{name}")
        records = item.get("records")
        if not isinstance(records, int) or isinstance(records, bool) or records < 1:
            raise ValueError(f"invalid_shard_record_count:{name}")
        observed = 0
        with path.open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                if not line.strip():
                    raise ValueError(f"blank_shard_line:{name}:{line_number}")
                row = json.loads(line)
                if not isinstance(row, dict) or not isinstance(row.get("messages"), list):
                    raise ValueError(f"invalid_shard_record:{name}:{line_number}")
                declared_split = row.get("split")
                if expected_split and declared_split is not None and declared_split != expected_split:
                    raise ValueError(f"wrong_shard_split:{name}:{line_number}")
                observed += 1
        if observed != records:
            raise ValueError(f"shard_record_count_mismatch:{name}")
        if item.get("bytes") != path.stat().st_size:
            raise ValueError(f"shard_byte_count_mismatch:{name}")
        paths.append(str(path))
        total += observed
    if total != manifest.get("total_records"):
        raise ValueError("manifest_total_record_count_mismatch")
    return {"paths": paths, "records": total, "manifest_sha256": sha256_file(manifest_path)}
