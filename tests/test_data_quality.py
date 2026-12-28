import unittest

from supy_ai.data.quality import analyze_records, classify_script


def record(user, answer, language="ar", category="unspecified"):
    return {
        "messages": [
            {"role": "user", "content": user},
            {"role": "assistant", "content": answer},
        ],
        "source": "curated",
        "license": "CC0-1.0",
        "language": language,
        "category": category,
    }


class DatasetQualityTests(unittest.TestCase):
    def test_script_profile_is_explicitly_heuristic(self):
        self.assertEqual(classify_script("مرحبا بالعالم"), "arabic")
        self.assertEqual(classify_script("hello world"), "latin")
        self.assertEqual(classify_script("مرحبا hello"), "mixed")
        self.assertEqual(classify_script("123 !!!"), "undetermined")

    def test_report_counts_duplicates_languages_and_categories(self):
        rows = [
            record("مرحبا", "أهلا", category="conversation"),
            record("hello", "hi", language="en", category="conversation"),
            record("مرحبا", "أهلا", category="conversation"),
        ]
        report = analyze_records(rows)
        self.assertEqual(report["records"], 3)
        self.assertEqual(report["duplicate_conversations"], 1)
        self.assertEqual(report["script_profile"], {"arabic": 2, "latin": 1})
        self.assertEqual(report["declared_languages"], {"ar": 2, "en": 1})
        self.assertIn("not language identification", report["limitations"][0])

    def test_invalid_rows_are_reported_not_counted(self):
        report = analyze_records([{"messages": []}])
        self.assertEqual(report["invalid_records"], 1)
        self.assertIn("invalid_records_present", report["warnings"])


if __name__ == "__main__":
    unittest.main()
