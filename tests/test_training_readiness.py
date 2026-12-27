import json
import tempfile
import unittest
from pathlib import Path

from training.readiness import build_readiness_report


def row(split, question):
    return {
        "messages": [
            {"role": "user", "content": question},
            {"role": "assistant", "content": "إجابة"},
        ],
        "source": "synthetic test",
        "license": "CC0-1.0",
        "language": "ar",
        "split": split,
    }


class TrainingReadinessTests(unittest.TestCase):
    def test_preflight_passes_disjoint_splits(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = {
                "vocab_size": 256, "hidden_size": 32, "intermediate_size": 64,
                "num_hidden_layers": 1, "num_attention_heads": 4,
                "num_key_value_heads": 2, "tie_word_embeddings": True,
            }
            (root / "config.json").write_text(json.dumps(config), encoding="utf-8")
            (root / "train.jsonl").write_text(json.dumps(row("train", "سؤال 1"), ensure_ascii=False) + "\n", encoding="utf-8")
            (root / "validation.jsonl").write_text(json.dumps(row("validation", "سؤال 2"), ensure_ascii=False) + "\n", encoding="utf-8")
            report = build_readiness_report(root / "config.json", root / "train.jsonl", root / "validation.jsonl", 1, 1000000)
            self.assertTrue(report["ready"])
            self.assertEqual(report["train_validation_overlap"], 0)

    def test_preflight_rejects_duplicate_content_across_splits(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = {
                "vocab_size": 256, "hidden_size": 32, "intermediate_size": 64,
                "num_hidden_layers": 1, "num_attention_heads": 4,
                "num_key_value_heads": 2, "tie_word_embeddings": True,
            }
            (root / "config.json").write_text(json.dumps(config), encoding="utf-8")
            (root / "train.jsonl").write_text(json.dumps(row("train", "نفس السؤال"), ensure_ascii=False) + "\n", encoding="utf-8")
            (root / "validation.jsonl").write_text(json.dumps(row("validation", "نفس السؤال"), ensure_ascii=False) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "train_validation_content_leakage"):
                build_readiness_report(root / "config.json", root / "train.jsonl", root / "validation.jsonl", 1, 1000000)


if __name__ == "__main__":
    unittest.main()
