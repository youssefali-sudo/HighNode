"""Checkpoint weight inventory and SHA-256 verification."""
import hashlib
import json
from pathlib import Path


INDEX_FILES = ("model.safetensors.index.json", "pytorch_model.bin.index.json")
SINGLE_FILES = ("model.safetensors", "pytorch_model.bin")


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def discover_weight_files(model_dir):
    root = Path(model_dir)
    names = []
    for index_name in INDEX_FILES:
        index_path = root / index_name
        if index_path.is_file():
            index = json.loads(index_path.read_text(encoding="utf-8"))
            weight_map = index.get("weight_map") if isinstance(index, dict) else None
            if not isinstance(weight_map, dict) or not weight_map:
                raise ValueError("invalid_weight_index:" + index_name)
            names.extend(sorted(set(weight_map.values())))
            break
    if not names:
        names = [name for name in SINGLE_FILES if (root / name).is_file()]
    if not names:
        raise ValueError("no_supported_model_weight_files")
    result = []
    for name in sorted(set(names)):
        path = (root / name).resolve()
        if path.parent != root.resolve() or not path.is_file():
            raise ValueError("invalid_or_missing_weight_shard:" + str(name))
        result.append({
            "path": name,
            "bytes": path.stat().st_size,
            "sha256": sha256_file(path),
        })
    return result


def verify_weight_files(model_dir, expected):
    if not isinstance(expected, list) or not expected:
        raise ValueError("manifest_weight_inventory_missing")
    actual = discover_weight_files(model_dir)
    if actual != expected:
        raise ValueError("checkpoint_weight_inventory_mismatch")
    return {
        "verified": True,
        "file_count": len(actual),
        "total_bytes": sum(item["bytes"] for item in actual),
    }
