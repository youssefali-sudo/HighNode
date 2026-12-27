import json
import tempfile
import unittest
from pathlib import Path

from supy_ai.data.prepare import prepare_dataset


def row(user, answer, source="curated", license_name="CC0"):
    return {
        "messages": [
            {"role": "user", "content": user},
            {"role": "assistant", "content": answer},
        ],
        "source": source,
        "license": license_name,
        "language": "ar",
    }


class DataPreparationTests(unittest.TestCase):
    def test_deduplicates_and_writes_reproducible_splits(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "input.jsonl"
            source.write_text(
                "\\n".join(json.dumps(item, ensure_ascii=False) for item in [
                    row("مرحبا", "أهلا"), row("مرحبا", "أهلا"),
                    row("ما عاصمة مصر؟", "القاهرة"),
                ]) + "\\n",
                encoding="utf-8",
            )
            first = prepare_dataset([source], root / "out-a", ["CC0"])
            second = prepare_dataset([source], root / "out-b", ["CC0"])
            self.assertEqual(first, second)
            self.assertEqual(first["input_records"], 3)
            self.assertEqual(first["unique_records"], 2)
            self.assertEqual(first["duplicates_removed"], 1)
            for split in ("train", "validation", "test"):
                self.assertEqual(
                    (root / "out-a" / f"{split}.jsonl").read_text(encoding="utf-8"),
                    (root / "out-b" / f"{split}.jsonl").read_text(encoding="utf-8"),
                )

    def test_rejects_unapproved_license(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "input.jsonl"
            source.write_text(json.dumps(row("hello", "world", license_name="unknown")) + "\\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "license_not_approved"):
                prepare_dataset([source], root / "out", ["CC0"])

    def test_rejects_empty_allowlist(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "approved_license_required"):
                prepare_dataset([], Path(temp) / "out", [])


if __name__ == "__main__":
    unittest.main()
