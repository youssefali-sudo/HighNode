import json
import tempfile
import unittest
from pathlib import Path

from training.audit_corpus import audit_jsonl


class CorpusAuditTests(unittest.TestCase):
    def test_disk_backed_audit_counts_duplicates_and_provenance(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "train.jsonl"
            row = {"messages": [{"role": "user", "content": "Q"}, {"role": "assistant", "content": "A"}], "source": "fixture", "license": "CC0-1.0", "language": "ar", "split": "train"}
            source.write_text("".join(json.dumps(item, ensure_ascii=False) + "\\n" for item in (row, row)), encoding="utf-8")
            result = audit_jsonl(source, root / "audit.sqlite3", "train")
            self.assertEqual(result["valid_records"], 2)
            self.assertEqual(result["unique_records"], 1)
            self.assertEqual(result["duplicate_records"], 1)
            self.assertEqual(result["licenses"], {"CC0-1.0": 2})

    def test_invalid_and_wrong_split_records_are_counted(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "mixed.jsonl"
            valid = {"messages": [{"role": "user", "content": "Q"}, {"role": "assistant", "content": "A"}], "source": "fixture", "license": "CC0-1.0", "split": "validation"}
            source.write_text(json.dumps(valid) + "\\nnot-json\\n", encoding="utf-8")
            result = audit_jsonl(source, root / "audit.sqlite3", "train")
            self.assertEqual(result["valid_records"], 0)
            self.assertEqual(result["invalid_records"], 2)


if __name__ == "__main__":
    unittest.main()
