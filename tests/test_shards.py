import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from training.shards import load_shard_manifest


class ShardManifestTests(unittest.TestCase):
    def make_manifest(self, root, rows):
        root = Path(root)
        shard = root / "part-000000.jsonl"
        raw = "".join(json.dumps(row) + "\n" for row in rows).encode()
        shard.write_bytes(raw)
        manifest = {
            "format": "highnode_jsonl_shards_v1",
            "total_records": len(rows),
            "shard_count": 1,
            "shards": [{
                "path": shard.name,
                "records": len(rows),
                "bytes": len(raw),
                "sha256": hashlib.sha256(raw).hexdigest(),
            }],
        }
        path = root / "manifest.json"
        path.write_text(json.dumps(manifest), encoding="utf-8")
        return path, shard

    def test_valid_manifest_returns_absolute_shard_paths(self):
        with tempfile.TemporaryDirectory() as directory:
            path, shard = self.make_manifest(directory, [{"messages": []}])
            result = load_shard_manifest(path)
            self.assertEqual(result["records"], 1)
            self.assertEqual(result["paths"], [str(shard.resolve())])

    def test_checksum_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path, shard = self.make_manifest(directory, [{"messages": []}])
            shard.write_text('{"messages": [], "changed": true}\n', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "checksum_mismatch"):
                load_shard_manifest(path)

    def test_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path, _ = self.make_manifest(directory, [{"messages": []}])
            manifest = json.loads(path.read_text())
            manifest["shards"][0]["path"] = "../outside.jsonl"
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid_shard_path"):
                load_shard_manifest(path)

    def test_split_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path, _ = self.make_manifest(directory, [{"messages": [], "split": "validation"}])
            with self.assertRaisesRegex(ValueError, "wrong_shard_split"):
                load_shard_manifest(path, expected_split="train")

    def test_record_count_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path, _ = self.make_manifest(directory, [{"messages": []}])
            manifest = json.loads(path.read_text())
            manifest["shards"][0]["records"] = 2
            path.write_text(json.dumps(manifest), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "record_count_mismatch"):
                load_shard_manifest(path)


if __name__ == "__main__":
    unittest.main()
