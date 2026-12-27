import json
import tempfile
import unittest
from pathlib import Path

from inference.runtime import LocalModelRuntime, validate_generation_request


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


if __name__ == "__main__":
    unittest.main()
