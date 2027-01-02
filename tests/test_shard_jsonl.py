import json
import tempfile
import unittest
from pathlib import Path

from training.shard_jsonl import shard_jsonl


class ShardJsonlTests(unittest.TestCase):
    def test_streams_records_into_bounded_shards_with_hashes(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "input.jsonl"
            rows = [
                {"messages": [{"role": "user", "content": f"سؤال {i}"}], "split": "train"}
                for i in range(5)
            ]
            source.write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows), encoding="utf-8")
            manifest = shard_jsonl(source, root / "shards", records_per_shard=2)
            self.assertEqual(manifest["total_records"], 5)
            self.assertEqual([item["records"] for item in manifest["shards"]], [2, 2, 1])
            for item in manifest["shards"]:
                shard = root / "shards" / item["path"]
                self.assertEqual(len(shard.read_text(encoding="utf-8").splitlines()), item["records"])
                self.assertEqual(len(item["sha256"]), 64)

    def test_rejects_invalid_record_and_cleans_partial_output(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "bad.jsonl"
            source.write_text('{"messages": []}\n{"wrong": true}\n', encoding="utf-8")
            output = root / "shards"
            with self.assertRaisesRegex(ValueError, "invalid_training_record:2"):
                shard_jsonl(source, output, records_per_shard=1)
            self.assertEqual(list(output.iterdir()), [])

    def test_rejects_nonempty_output_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "input.jsonl"
            source.write_text('{"messages": []}\n', encoding="utf-8")
            output = root / "shards"
            output.mkdir()
            (output / "keep").write_text("x", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "output_directory_must_be_empty"):
                shard_jsonl(source, output)


if __name__ == "__main__":
    unittest.main()
