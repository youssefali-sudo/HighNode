import json
import unittest
from pathlib import Path

from tokenizer.train_tokenizer import SPECIAL_TOKENS


class TokenizerModelContractTests(unittest.TestCase):
    def test_model_configs_match_supys_reserved_token_order(self):
        expected = {
            "pad_token_id": SPECIAL_TOKENS.index("[PAD]"),
            "bos_token_id": SPECIAL_TOKENS.index("[BOS]"),
            "eos_token_id": SPECIAL_TOKENS.index("[EOS]"),
        }
        for path in (
            Path("configs/model/supy-base.json"),
            Path("configs/model/supy-tiny-smoke.json"),
        ):
            config = json.loads(path.read_text(encoding="utf-8"))
            with self.subTest(path=str(path)):
                for key, token_id in expected.items():
                    self.assertEqual(config[key], token_id)


if __name__ == "__main__":
    unittest.main()
