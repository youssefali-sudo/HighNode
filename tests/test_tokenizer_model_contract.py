import json
import unittest
from pathlib import Path

from tokenizer.train_tokenizer import CHAT_TEMPLATE, SPECIAL_TOKENS


class TokenizerModelContractTests(unittest.TestCase):
    def test_chat_template_matches_training_role_marker_format(self):
        self.assertIn("[SYSTEM]\n{{ message['content'] }}\n", CHAT_TEMPLATE)
        self.assertIn("[USER]\n{{ message['content'] }}\n", CHAT_TEMPLATE)
        self.assertIn("[ASSISTANT]\n{{ message['content'] }}{{ eos_token }}\n", CHAT_TEMPLATE)
        self.assertIn("[ASSISTANT]\n{% endif %}", CHAT_TEMPLATE)

    def test_model_configs_match_highnodes_reserved_token_order(self):
        expected = {
            "pad_token_id": SPECIAL_TOKENS.index("[PAD]"),
            "bos_token_id": SPECIAL_TOKENS.index("[BOS]"),
            "eos_token_id": SPECIAL_TOKENS.index("[EOS]"),
        }
        for path in (
            Path("configs/model/highnode-base.json"),
            Path("configs/model/highnode-tiny-smoke.json"),
        ):
            config = json.loads(path.read_text(encoding="utf-8"))
            with self.subTest(path=str(path)):
                for key, token_id in expected.items():
                    self.assertEqual(config[key], token_id)


if __name__ == "__main__":
    unittest.main()
