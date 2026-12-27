import unittest

from supy_ai.tokenizer_quality import evaluate_tokenizer


class FakeTokenizer:
    unk_token_id = 0

    def encode(self, text, add_special_tokens=False):
        return [ord(char) for char in text]

    def decode(self, token_ids, skip_special_tokens=False):
        return "".join(chr(token_id) for token_id in token_ids)


class TokenizerQualityTests(unittest.TestCase):
    def test_arabic_and_english_round_trip(self):
        report = evaluate_tokenizer(FakeTokenizer(), ["مرحبا", "SUPY AI", ""])
        self.assertEqual(report["samples"], 2)
        self.assertEqual(report["round_trip_exact_rate"], 1.0)
        self.assertEqual(report["arabic_samples"], 1)
        self.assertEqual(report["latin_samples"], 1)
        self.assertEqual(report["unknown_tokens"], 0)

    def test_empty_samples_rejected(self):
        with self.assertRaisesRegex(ValueError, "no_nonempty_text_samples"):
            evaluate_tokenizer(FakeTokenizer(), ["", "  "])


if __name__ == "__main__":
    unittest.main()
