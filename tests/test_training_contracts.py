import json
import tempfile
import unittest
from pathlib import Path

from training.train import check_jsonl


def record(split):
    return {
        "messages": [
            {"role": "user", "content": "سؤال"},
            {"role": "assistant", "content": "جواب"},
        ],
        "source": "test",
        "license": "CC0",
        "split": split,
    }


class TrainingInputTests(unittest.TestCase):
    def test_accepts_expected_split(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "train.jsonl"
            path.write_text(json.dumps(record("train"), ensure_ascii=False) + "\n", encoding="utf-8")
            self.assertEqual(check_jsonl(path, "train"), 1)

    def test_rejects_validation_data_as_training_input(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "validation.jsonl"
            path.write_text(json.dumps(record("validation"), ensure_ascii=False) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "wrong_split"):
                check_jsonl(path, "train")

    def test_rejects_empty_dataset(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "empty.jsonl"
            path.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "empty_dataset"):
                check_jsonl(path, "train")


if __name__ == "__main__":
    unittest.main()
