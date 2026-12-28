import json
import tempfile
import unittest
from pathlib import Path

from training.distributed import load_fsdp_config, resolve_resume_checkpoint


class DistributedTrainingConfigTests(unittest.TestCase):
    def test_loads_supported_fsdp_config(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "fsdp.json"
            path.write_text(json.dumps({"fsdp_use_orig_params": True}), encoding="utf-8")
            self.assertEqual(load_fsdp_config(path), {"fsdp_use_orig_params": True})

    def test_rejects_unknown_fsdp_config_key(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "fsdp.json"
            path.write_text(json.dumps({"execute_shell": True}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unsupported_fsdp_config_keys"):
                load_fsdp_config(path)

    def test_rejects_non_object_fsdp_config(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "fsdp.json"
            path.write_text("[]", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "fsdp_config_must_be_object"):
                load_fsdp_config(path)

    def test_accepts_explicit_checkpoint_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            checkpoint = Path(temp) / "checkpoint-10"
            checkpoint.mkdir()
            self.assertEqual(resolve_resume_checkpoint(str(checkpoint), temp), str(checkpoint.resolve()))

    def test_rejects_missing_checkpoint_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "resume_checkpoint_directory_missing"):
                resolve_resume_checkpoint(str(Path(temp) / "missing"), temp)


if __name__ == "__main__":
    unittest.main()
