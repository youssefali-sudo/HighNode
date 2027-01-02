import tempfile
import unittest
from pathlib import Path

from supy_ai.tokenizer_quality import evaluate_tokenizer
from tokenizer.train_tokenizer import inspect_corpus


class FakeTokenizer:
    unk_token_id = 0

    def encode(self, text, add_special_tokens=False):
        return [ord(char) for char in text]

    def decode(self, token_ids, skip_special_tokens=False):
        return "".join(chr(token_id) for token_id in token_ids)

    def __call__(self, text, add_special_tokens=False, return_offsets_mapping=False):
        result = {"input_ids": self.encode(text, add_special_tokens=add_special_tokens)}
        if return_offsets_mapping:
            result["offset_mapping"] = [(index, index + 1) for index in range(len(text))]
        return result


class TokenizerTests(unittest.TestCase):
    def test_round_trip_for_arabic_and_latin(self):
        report = evaluate_tokenizer(FakeTokenizer(), ["مرحبا", "SUPY AI", ""])
        self.assertEqual(report["samples"], 2)
        self.assertEqual(report["round_trip_exact_rate"], 1.0)
        self.assertEqual(report["arabic_samples"], 1)
        self.assertEqual(report["latin_samples"], 1)

    def test_empty_evaluation_rejected(self):
        with self.assertRaisesRegex(ValueError, "no_nonempty_text_samples"):
            evaluate_tokenizer(FakeTokenizer(), ["", "  "])

    def test_corpus_manifest_contains_hash_and_counts(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "arabic.txt"
            path.write_text("مرحبا\nأهلا\n", encoding="utf-8")
            manifest = inspect_corpus([path])
            self.assertEqual(manifest["total_nonempty_lines"], 2)
            self.assertEqual(len(manifest["files"][0]["sha256"]), 64)

    def test_empty_corpus_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "empty.txt"
            path.write_text("\n  \n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "empty_text_corpus"):
                inspect_corpus([path])


if __name__ == "__main__":
    unittest.main()
