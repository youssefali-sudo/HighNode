import unittest
from collections import Counter

from scripts.generate_synthetic_multidomain import build_splits, split_for, task_groups


class SyntheticMultiDomainTests(unittest.TestCase):
    def test_generation_is_deterministic(self):
        self.assertEqual(build_splits(123), build_splits(123))

    def test_ground_truths_are_exact_for_all_rule_groups(self):
        for key, category, en, ar, answer in task_groups():
            self.assertTrue(key and category and en and ar and answer != "")
            if key.startswith(("arith-add-", "code-add-")):
                _, _, a, b = key.split("-")
                self.assertEqual(answer, str(int(a) + int(b)))
            elif key.startswith("arith-sub-"):
                _, _, a, b = key.split("-")
                self.assertEqual(answer, str(int(a) - int(b)))
            elif key.startswith(("arith-mul-", "code-mul-")):
                _, _, a, b = key.split("-")
                self.assertEqual(answer, str(int(a) * int(b)))

    def test_all_splits_cover_every_language_and_category(self):
        splits = build_splits(42)
        expected_categories = {"arithmetic", "boolean_logic", "string_transform", "python_output"}
        self.assertEqual(sum(len(rows) for rows in splits.values()), len(task_groups()) * 2)
        for name, rows in splits.items():
            self.assertTrue(rows)
            self.assertTrue(all(row["split"] == name for row in rows))
            self.assertEqual({row["language"] for row in rows}, {"ar", "en"})
            self.assertEqual({row["category"] for row in rows}, expected_categories)
            counts = Counter((row["category"], row["language"]) for row in rows)
            for category in expected_categories:
                self.assertEqual(counts[(category, "ar")], counts[(category, "en")])

    def test_expanded_arithmetic_operations_are_present(self):
        keys = {row[0] for row in task_groups()}
        self.assertIn("arith-mod-7-3", keys)
        self.assertIn("arith-div-12-3", keys)
        self.assertIn("arith-power-2-4", keys)
        self.assertIn("code-sub-8-3", keys)

    def test_bilingual_variants_are_kept_in_the_same_split(self):
        splits = build_splits(42)
        for key, category, en, ar, answer in task_groups():
            expected_split = split_for(key, 42)
            rows = splits[expected_split]
            english = [
                row for row in rows
                if row["language"] == "en"
                and row["category"] == category
                and row["messages"][0]["content"] == en
                and row["messages"][1]["content"] == answer
            ]
            arabic = [
                row for row in rows
                if row["language"] == "ar"
                and row["category"] == category
                and row["messages"][0]["content"] == ar
                and row["messages"][1]["content"] == answer
            ]
            self.assertEqual(len(english), 1, key)
            self.assertEqual(len(arabic), 1, key)


if __name__ == "__main__":
    unittest.main()
