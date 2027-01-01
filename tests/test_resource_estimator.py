import unittest

from supy_ai.resource_estimator import estimate_memory


CONFIG = {
    "vocab_size": 256, "hidden_size": 32, "intermediate_size": 64,
    "num_hidden_layers": 2, "num_attention_heads": 4,
    "num_key_value_heads": 2, "tie_word_embeddings": True,
}


class ResourceEstimatorTests(unittest.TestCase):
    def test_training_estimate_includes_optimizer_and_activation_allowance(self):
        result = estimate_memory(CONFIG, sequence_length=128, batch_size=2, training=True)
        parts = result["components_bytes"]
        self.assertGreater(parts["adam_fp32_moments"], 0)
        self.assertGreater(parts["activation_allowance"], 0)
        self.assertGreater(result["recommended_memory_bytes"], result["subtotal_bytes"])

    def test_inference_has_no_training_states(self):
        result = estimate_memory(CONFIG, sequence_length=64, training=False)
        parts = result["components_bytes"]
        self.assertEqual(parts["gradients"], 0)
        self.assertEqual(parts["adam_fp32_moments"], 0)
        self.assertEqual(parts["activation_allowance"], 0)
        self.assertGreater(parts["kv_cache"], 0)

    def test_rejects_invalid_shapes_and_dtype(self):
        with self.assertRaisesRegex(ValueError, "sequence_length"):
            estimate_memory(CONFIG, sequence_length=0)
        with self.assertRaisesRegex(ValueError, "unsupported_dtype"):
            estimate_memory(CONFIG, sequence_length=32, dtype="int8")


if __name__ == "__main__":
    unittest.main()
