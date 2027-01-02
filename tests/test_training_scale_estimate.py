import unittest

from training.estimate_training_scale import estimate_training_scale


class TrainingScaleEstimateTests(unittest.TestCase):
    def test_known_scale_arithmetic(self):
        result = estimate_training_scale(100_000)
        self.assertAlmostEqual(result["estimated_days"], 115.7407407407)
        self.assertEqual(result["target_tokens"], 1_000_000_000_000)

    def test_accepts_consistent_measured_sample(self):
        result = estimate_training_scale(100, 1_000, 10, 1_000)
        self.assertEqual(result["estimated_seconds"], 10)

    def test_rejects_mismatched_measured_throughput(self):
        with self.assertRaisesRegex(ValueError, "throughput_does_not_match"):
            estimate_training_scale(100, 1_000, 10, 500)

    def test_rejects_invalid_inputs(self):
        for value in (0, -1, float("inf"), float("nan"), True):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    estimate_training_scale(value)
        with self.assertRaisesRegex(ValueError, "must_be_supplied_together"):
            estimate_training_scale(10, measured_seconds=5)


if __name__ == "__main__":
    unittest.main()
