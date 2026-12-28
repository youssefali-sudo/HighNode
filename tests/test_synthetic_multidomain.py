import unittest
from collections import Counter

from scripts.generate_synthetic_multidomain import build_splits, task_groups


class SyntheticMultiDomainTests(unittest.TestCase):
    def test_generation_is_deterministic(self):
        self.assertEqual(build_splits(123), build_splits(123))

    def test_ground_truths_are_exact_for_all_rule_groups(self):
        for key, category, en, ar, answer in task_groups():
            self.assertTrue(key and category and en and ar and answer != "")
            if key.startswith("arith-add-"):
                _, _, a, b = key.split("-")
                self.assertEqual(answer, str(int(a) + int(b)))
            elif key.startswith("arith-sub-"):
                _, _, a, b = key.split("-")
                self.assertEqual(answer, str(int(a) - int(b)))
            elif key.startswith("arith-mul-"):
                _, _, a, b = key.split("-")
                self.assertEqual(answer, str(int(a) * int(b)))
            elif key.startswith("code-add-"):
                _, _, a, b = key.split("-")
                self.assertEqual(answer, str(int(a) + int(b)))
            elif key.startswith("code-mul-"):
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

    def test_bilingual_variants_never_cross_splits(self):
        locations = {}
        for split, rows in build_splits(42).items():
            for row in rows:
                prompt = row["messages"][0]["content"]
                answer = row["messages"][1]["content"]
                key = (row["category"], answer, prompt.split()[-1])
                locations.setdefault(key, set()).add(split)
        self.assertTrue(all(len(value) == 1 for value in locations.values()))


if __name__ == "__main__":
    unittest.main()
