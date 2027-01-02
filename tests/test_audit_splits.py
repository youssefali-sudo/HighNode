import json
import tempfile
import unittest
from pathlib import Path

from training.audit_splits import audit_splits


def row(question, answer, split):
    return {
        "messages": [
            {"role": "user", "content": question},
            {"role": "assistant", "content": answer},
        ],
        "source": "fixture",
        "license": "CC0-1.0",
        "language": "ar",
        "split": split,
    }


class SplitLeakageTests(unittest.TestCase):
    def test_disjoint_splits_pass(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            files = {}
            for split in ("train", "validation", "test"):
                files[split] = root / f"{split}.jsonl"
                files[split].write_text(
                    json.dumps(row(f"سؤال {split}", f"إجابة {split}", split), ensure_ascii=False) + "\\n",
                    encoding="utf-8",
                )
            report = audit_splits(files, root / "audit.sqlite3")
            self.assertEqual(report["cross_split_duplicate_count"], 0)
            self.assertEqual(report["invalid_records"], {"train": 0, "validation": 0, "test": 0})

    def test_whitespace_normalized_cross_split_duplicate_is_found(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            train = root / "train.jsonl"
            validation = root / "validation.jsonl"
            test = root / "test.jsonl"
            train.write_text(json.dumps(row("ما هو   ٢ + ٢؟", "٤", "train"), ensure_ascii=False) + "\\n", encoding="utf-8")
            validation.write_text(json.dumps(row("ما هو ٢ + ٢؟", "٤", "validation"), ensure_ascii=False) + "\\n", encoding="utf-8")
            test.write_text(json.dumps(row("سؤال مستقل", "إجابة مستقلة", "test"), ensure_ascii=False) + "\\n", encoding="utf-8")
            report = audit_splits(
                {"train": train, "validation": validation, "test": test},
                root / "audit.sqlite3",
            )
            self.assertEqual(report["cross_split_duplicate_count"], 1)
            self.assertEqual(report["cross_split_duplicates"][0]["first_split"], "train")
            self.assertEqual(report["cross_split_duplicates"][0]["duplicate_split"], "validation")

    def test_existing_database_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            files = {}
            for split in ("train", "validation", "test"):
                files[split] = root / f"{split}.jsonl"
                files[split].write_text(json.dumps(row(split, split, split)) + "\\n", encoding="utf-8")
            database = root / "audit.sqlite3"
            database.write_text("keep", encoding="utf-8")
            with self.assertRaises(FileExistsError):
                audit_splits(files, database)
            self.assertEqual(database.read_text(encoding="utf-8"), "keep")


if __name__ == "__main__":
    unittest.main()
