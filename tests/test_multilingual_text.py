import unittest

from supy_ai.multilingual import normalize_text, profile_text, validate_language_tag


class MultilingualTextTests(unittest.TestCase):
    def test_normalization_preserves_arabic_diacritics_and_joiners(self):
        source = "  السَّلَام\r\n  world  "
        self.assertEqual(normalize_text(source), "السَّلَام\nworld")

    def test_mixed_scripts_and_bidi_hints(self):
        result = profile_text("مرحبا world 日本語")
        self.assertTrue({"Arab", "Latn", "Hani"}.issubset(set(result.scripts)))
        self.assertTrue(result.has_rtl)
        self.assertTrue(result.has_ltr)

    def test_language_tags_are_not_limited_to_a_fixed_allowlist(self):
        self.assertEqual(validate_language_tag("zh-Hant-TW"), "zh-Hant-TW")
        self.assertEqual(validate_language_tag("sw"), "sw")

    def test_invalid_language_tags_are_rejected(self):
        for tag in ("", "1a", "en--US", "en-@"):
            with self.subTest(tag=tag):
                with self.assertRaises(ValueError):
                    validate_language_tag(tag)

    def test_non_string_inputs_are_rejected(self):
        with self.assertRaises(TypeError):
            normalize_text(None)
        with self.assertRaises(TypeError):
            validate_language_tag(None)


if __name__ == "__main__":
    unittest.main()
