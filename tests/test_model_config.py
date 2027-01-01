import unittest

from supy_ai.model_config import count_model_parameters


class ModelConfigTests(unittest.TestCase):
    def test_tiny_llama_parameter_count(self):
        config = {
            "vocab_size": 256,
            "hidden_size": 128,
            "intermediate_size": 352,
            "num_hidden_layers": 2,
            "num_attention_heads": 4,
            "num_key_value_heads": 2,
        }
        result = count_model_parameters(config)
        expected = 2 * 256 * 128 + 2 * (
            2 * 128 * 128 + 2 * 128 * 64 + 3 * 128 * 352 + 2 * 128
        ) + 128
        self.assertEqual(result["parameters"], expected)

    def test_rejects_incompatible_grouped_query_heads(self):
        config = {
            "vocab_size": 100,
            "hidden_size": 128,
            "intermediate_size": 256,
            "num_hidden_layers": 2,
            "num_attention_heads": 4,
            "num_key_value_heads": 3,
        }
        with self.assertRaisesRegex(ValueError, "divisible"):
            count_model_parameters(config)

    def test_tied_embeddings_count_once(self):
        config = {
            "vocab_size": 10,
            "hidden_size": 8,
            "intermediate_size": 16,
            "num_hidden_layers": 1,
            "num_attention_heads": 2,
            "num_key_value_heads": 1,
            "tie_word_embeddings": True,
        }
        result = count_model_parameters(config)
        self.assertEqual(result["components"]["output_head"], 0)


    def test_highnode_1b_architecture_is_in_target_range(self):
        import json
        from pathlib import Path

        config_path = Path(__file__).resolve().parents[1] / "configs/model/highnode-1b-dense.json"
        config = json.loads(config_path.read_text(encoding="utf-8"))
        result = count_model_parameters(config)
        self.assertGreaterEqual(result["parameters"], 1_000_000_000)
        self.assertLessEqual(result["parameters"], 1_100_000_000)
        self.assertEqual(config["status"], "architecture_configuration_only_not_trained_weights")


if __name__ == "__main__":
    unittest.main()
