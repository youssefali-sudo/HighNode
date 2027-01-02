import unittest
from collections import UserDict

from training.run_accounting import TrainingTokenCounter


class TrainingTokenCounterTests(unittest.TestCase):
    def test_counts_unpadded_inputs_and_nonignored_labels(self):
        counter = TrainingTokenCounter()
        counter.record({
            "attention_mask": [[1, 1, 1, 0], [1, 1, 0, 0]],
            "labels": [[5, 6, 7, -100], [8, -100, -100, -100]],
        })
        self.assertEqual(counter.input_tokens, 5)
        self.assertEqual(counter.supervised_tokens, 4)
        self.assertEqual(counter.microbatches, 1)

    def test_accepts_mapping_like_batch_objects(self):
        counter = TrainingTokenCounter()
        counter.record(UserDict({"attention_mask": [[1, 1, 0]], "labels": [[1, 2, -100]]}))
        self.assertEqual(counter.input_tokens, 2)
        self.assertEqual(counter.supervised_tokens, 2)

    def test_accumulates_gradient_accumulation_microbatches(self):
        counter = TrainingTokenCounter()
        batch = {"attention_mask": [[1, 1]], "labels": [[1, 2]]}
        counter.record(batch)
        counter.record(batch)
        self.assertEqual(counter.input_tokens, 4)
        self.assertEqual(counter.supervised_tokens, 4)
        self.assertEqual(counter.microbatches, 2)

    def test_requires_mask_and_labels(self):
        counter = TrainingTokenCounter()
        with self.assertRaisesRegex(ValueError, "attention_mask_required"):
            counter.record({"input_ids": [[1, 2]], "labels": [[1, 2]]})
        with self.assertRaisesRegex(ValueError, "labels_required"):
            counter.record({"attention_mask": [[1, 1]]})


if __name__ == "__main__":
    unittest.main()
