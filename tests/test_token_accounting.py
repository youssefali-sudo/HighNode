import unittest

from training.token_accounting import count_dataset_tokens


class TokenAccountingTests(unittest.TestCase):
    def test_counts_tokens_after_truncation(self):
        rows = [
            {"input_ids": [1, 2, 3], "labels": [-100, 2, 3]},
            {"input_ids": [4, 5], "labels": [-100, -100]},
        ]
        result = count_dataset_tokens(rows, "train")
        self.assertEqual(result["examples"], 2)
        self.assertEqual(result["input_tokens_after_truncation"], 5)
        self.assertEqual(result["supervised_tokens"], 2)
        self.assertEqual(len(result["row_fingerprint_sha256"]), 64)

    def test_rejects_missing_input_ids(self):
        with self.assertRaisesRegex(ValueError, "missing_input_ids"):
            count_dataset_tokens([{"labels": [1]}], "train")

    def test_rejects_mismatched_labels(self):
        with self.assertRaisesRegex(ValueError, "invalid_labels"):
            count_dataset_tokens([{"input_ids": [1, 2], "labels": [1]}], "train")

    def test_rejects_empty_split(self):
        with self.assertRaisesRegex(ValueError, "empty_tokenized_split"):
            count_dataset_tokens([], "validation")

    def test_fingerprint_is_deterministic(self):
        rows = [{"input_ids": [10, 11]}]
        self.assertEqual(
            count_dataset_tokens(rows, "train")["row_fingerprint_sha256"],
            count_dataset_tokens(rows, "train")["row_fingerprint_sha256"],
        )


if __name__ == "__main__":
    unittest.main()
