import unittest

from scripts.generate_synthetic_multidomain import build_splits


class MultiDomainGeneratorTests(unittest.TestCase):
    def test_task_ids_never_cross_splits(self):
        splits = build_splits(seed=42)
        task_sets = {
            name: {row["task_id"] for row in rows}
            for name, rows in splits.items()
        }
        self.assertFalse(task_sets["train"] & task_sets["validation"])
        self.assertFalse(task_sets["train"] & task_sets["test"])
        self.assertFalse(task_sets["validation"] & task_sets["test"])

    def test_each_task_has_both_language_variants_in_one_split(self):
        splits = build_splits(seed=42)
        for rows in splits.values():
            by_task = {}
            for row in rows:
                by_task.setdefault(row["task_id"], set()).add(row["language"])
            self.assertTrue(by_task)
            self.assertTrue(all(languages == {"ar", "en"} for languages in by_task.values()))

    def test_generation_is_deterministic(self):
        first = build_splits(seed=17)
        second = build_splits(seed=17)
        self.assertEqual(first, second)


if __name__ == "__main__":
    unittest.main()
