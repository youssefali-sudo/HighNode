"""Regression tests for the generated arithmetic research corpus."""
import unittest
from collections import Counter

from scripts.generate_synthetic_arithmetic import examples, make_groups, split_for


class SyntheticArithmeticTests(unittest.TestCase):
    def test_generator_is_deterministic(self):
        self.assertEqual(examples(seed=17), examples(seed=17))

    def test_arithmetic_ground_truth_is_exact(self):
        for operation, left, right, answer in make_groups():
            if operation == "add":
                expected = left + right
            elif operation == "subtract":
                expected = left - right
            elif operation == "multiply":
                expected = left * right
            else:
                self.fail(f"unknown_operation:{operation}")
            self.assertEqual(answer, expected)

    def test_bilingual_variants_stay_in_same_split(self):
        splits = examples(seed=42)
        locations = {}
        for split, rows in splits.items():
            for row in rows:
                prompt = row["messages"][0]["content"]
                answer = row["messages"][1]["content"]
                language = row["language"]
                key = (answer, prompt.split()[-1] if language == "ar" else prompt.split()[-1])
                # The arithmetic expression is reconstructed from each language's prompt.
                import re
                numbers = [int(value) for value in re.findall(r"\\d+", prompt)]
                operator = (
                    "add" if "+" in prompt or "plus" in prompt else
                    "subtract" if "-" in prompt or "minus" in prompt else "multiply"
                )
                operands = tuple(numbers)
                group = (operator, *operands)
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
