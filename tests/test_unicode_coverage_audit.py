import tempfile
import unittest
from pathlib import Path

from tokenizer.audit_unicode_coverage import audit_files, script_of


class UnicodeCoverageAuditTests(unittest.TestCase):
    def test_detects_multiple_writing_systems(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.txt"
            path.write_text("مرحبا hello 日本語", encoding="utf-8")
            report = audit_files([path])
        self.assertIn("Arabic", report["script_counts"])
        self.assertIn("Latin", report["script_counts"])
        self.assertIn("Han", report["script_counts"])
        self.assertGreater(report["total_codepoints"], 0)

    def test_reports_replacement_and_control_characters(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.txt"
            path.write_text("ok\ufffd\x01", encoding="utf-8")
            report = audit_files([path])
        self.assertEqual(report["replacement_characters"], 1)
        self.assertEqual(report["unexpected_control_characters"], 1)

    def test_common_characters_are_not_misclassified_as_languages(self):
        self.assertEqual(script_of(" "), "Common")
        self.assertEqual(script_of("7"), "Common")

    def test_combining_diacritics_are_inherited(self):
        self.assertEqual(script_of("\u064e"), "Inherited")
        self.assertEqual(script_of("\u0301"), "Inherited")


if __name__ == "__main__":
    unittest.main()
