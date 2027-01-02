import unittest

from supy_ai.tokenizer_quality import character_script, evaluate_tokenizer, scripts_in


class FakeTokenizer:
    unk_token_id = 0

    def __call__(self, text, add_special_tokens=False, return_offsets_mapping=False):
        return {
            "input_ids": [ord(char) for char in text],
            "offset_mapping": [(i, i + 1) for i in range(len(text))],
        }

    def decode(self, token_ids, skip_special_tokens=False):
        return "".join(chr(token_id) for token_id in token_ids)


class TokenizerQualityTests(unittest.TestCase):
    def test_detects_multiple_unicode_scripts(self):
        self.assertEqual(character_script("م"), "Arabic")
        self.assertEqual(character_script("A"), "Latin")
        self.assertEqual(character_script("Ж"), "Cyrillic")
        self.assertEqual(character_script("あ"), "Hiragana")
        self.assertEqual(character_script("カ"), "Katakana")
        self.assertEqual(character_script("한"), "Hangul")
        self.assertEqual(character_script("中"), "Han")
        self.assertIsNone(character_script("7"))
        self.assertEqual(
            scripts_in("مرحبا Hello Привет नमस्ते ไทย 中文"),
            {"Arabic", "Latin", "Cyrillic", "Devanagari", "Thai", "Han"},
        )

    def test_round_trip_and_script_report(self):
        report = evaluate_tokenizer(
            FakeTokenizer(),
            ["مرحبا", "SUPY AI", "Привет", "नमस्ते", "中文", "あいうえお", "한글"],
        )
        self.assertEqual(report["samples"], 7)
        self.assertEqual(report["round_trip_exact_rate"], 1.0)
        self.assertEqual(report["arabic_samples"], 1)
        self.assertEqual(report["latin_samples"], 1)
        self.assertEqual(report["script_coverage"]["Cyrillic"]["samples"], 1)
        self.assertEqual(report["script_coverage"]["Devanagari"]["round_trip_exact_rate"], 1.0)
        self.assertEqual(report["script_coverage"]["Arabic"]["tokens_per_letter"], 1.0)
        self.assertIn("Han", report["scripts_detected"])
        self.assertIn("not measure language", report["warning"])

    def test_mixed_script_token_is_attributed_to_each_overlapping_script(self):
        report = evaluate_tokenizer(FakeTokenizer(), ["Aم"])
        self.assertEqual(report["script_coverage"]["Latin"]["tokens_overlapping_script"], 1)
        self.assertEqual(report["script_coverage"]["Arabic"]["tokens_overlapping_script"], 1)

    def test_empty_samples_rejected(self):
        with self.assertRaisesRegex(ValueError, "no_nonempty_text_samples"):
            evaluate_tokenizer(FakeTokenizer(), ["", "  "])


if __name__ == "__main__":
    unittest.main()
