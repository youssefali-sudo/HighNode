"""Regression tests for the generated arithmetic research corpus."""
import re
import unittest
from collections import Counter

from scripts.generate_synthetic_arithmetic import examples, make_groups


class SyntheticArithmeticTests(unittest.TestCase):
    def test_generator_is_deterministic(self):
        self.assertEqual(examples(seed=17), examples(seed=17))

    def test_arithmetic_ground_truth_is_exact(self):
        for operation, left, right, answer in make_groups():
            expected = {
                "add": left + right,
                "subtract": left - right,
                "multiply": left * right,
            }[operation]
            self.assertEqual(answer, expected)

    def test_bilingual_variants_stay_in_same_split(self):
        locations = {}
        for split, rows in examples(seed=42).items():
            for row in rows:
                prompt = row["messages"][0]["content"]
                language = row["language"]
                numbers = tuple(int(value) for value in re.findall(r"\d+", prompt))
                operator = (
                    "add" if "+" in prompt or "plus" in prompt else
                    "subtract" if "-" in prompt or "minus" in prompt else "multiply"
                )
                group = (operator, *numbers)
                self.assertNotIn((group, language), locations)
                locations[(group, language)] = split
        for (group, language), split in locations.items():
            other = "en" if language == "ar" else "ar"
            self.assertEqual(locations[(group, other)], split)

    def test_every_split_has_both_languages_and_valid_record_counts(self):
        splits = examples(seed=42)
        self.assertEqual(sum(map(len, splits.values())), 1420)
        for split, rows in splits.items():
            counts = Counter(row["language"] for row in rows)
            self.assertEqual(set(counts), {"ar", "en"})
            self.assertEqual(counts["ar"], counts["en"])
            self.assertTrue(all(row["split"] == split for row in rows))


if __name__ == "__main__":
    unittest.main()
