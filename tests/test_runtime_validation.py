import json
import tempfile
import unittest
from pathlib import Path

from inference.runtime import (
    LocalModelRuntime,
    format_chat_prompt,
    validate_generation_request,
)
from training.assistant_mask import build_chat_example


class RuntimeContracts(unittest.TestCase):
    def test_no_remote_fallback(self):
        with tempfile.TemporaryDirectory() as temp:
            runtime = LocalModelRuntime(str(Path(temp) / "missing"))
            with self.assertRaises(FileNotFoundError):
                runtime.load()

    def test_unloaded_generation(self):
        runtime = LocalModelRuntime("missing")
        with self.assertRaisesRegex(RuntimeError, "model_not_loaded"):
            runtime.generate("hello")

    def test_valid_generation_request(self):
        validate_generation_request("hello", 32, 0.0, 1.0)

    def test_rejects_invalid_generation_parameters(self):
        for args in [
            ("hello", 0, 0.7, 0.9),
            ("hello", 10, float("nan"), 0.9),
            ("hello", 10, 0.7, 0.0),
            (" ", 10, 0.7, 0.9),
            ("hello", True, 0.7, 0.9),
        ]:
            with self.subTest(args=args):
                with self.assertRaises(ValueError):
                    validate_generation_request(*args)

    def test_inference_prompt_is_exact_training_prefix(self):
        class FallbackTokenizer:
            chat_template = None

        prompt_messages = [
            {"role": "system", "content": "Be concise."},
            {"role": "user", "content": "ما عاصمة مصر؟"},
        ]
        training_messages = prompt_messages + [
            {"role": "assistant", "content": "القاهرة."}
        ]
        prompt = format_chat_prompt(prompt_messages, FallbackTokenizer())
        rendered = build_chat_example(training_messages, eos_token="[EOS]")
        assistant_start = rendered["assistant_spans"][0][0]
        self.assertEqual(prompt, rendered["text"][:assistant_start])
        self.assertTrue(prompt.endswith("[ASSISTANT]\n"))

    def test_inference_rejects_non_alternating_messages(self):
        class FallbackTokenizer:
            chat_template = None

        with self.assertRaisesRegex(ValueError, "conversation_roles_must_alternate"):
            format_chat_prompt([
                {"role": "user", "content": "first"},
                {"role": "user", "content": "second"},
            ], FallbackTokenizer())


if __name__ == "__main__":
    unittest.main()
