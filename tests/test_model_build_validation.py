import json
import tempfile
import unittest
from pathlib import Path

from model.build_model import validate_model_config


BASE = {
    "vocab_size": 263,
    "hidden_size": 128,
    "intermediate_size": 352,
    "num_hidden_layers": 2,
    "num_attention_heads": 4,
    "num_key_value_heads": 2,
    "max_position_embeddings": 128,
    "bos_token_id": 2,
    "eos_token_id": 3,
    "pad_token_id": 0,
}


class ModelBuildValidationTests(unittest.TestCase):
    def test_accepts_tiny_config(self):
        self.assertIs(validate_model_config(dict(BASE)), not None)

    def test_rejects_special_token_outside_vocab(self):
        config = dict(BASE, eos_token_id=263)
        with self.assertRaisesRegex(ValueError, "outside_vocabulary"):
            validate_model_config(config)

    def test_rejects_duplicate_special_token_ids(self):
        config = dict(BASE, eos_token_id=2)
        with self.assertRaisesRegex(ValueError, "must_be_distinct"):
            validate_model_config(config)

    def test_rejects_incompatible_attention_shapes(self):
        config = dict(BASE, num_key_value_heads=3)
        with self.assertRaisesRegex(ValueError, "divisible"):
            validate_model_config(config)


if __name__ == "__main__":
    unittest.main()
