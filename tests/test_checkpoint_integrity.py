import json
import tempfile
import unittest
from pathlib import Path

from training.checkpoint_integrity import discover_weight_files, verify_weight_files


class CheckpointIntegrityTests(unittest.TestCase):
    def test_single_weight_file_hash_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "model.safetensors").write_bytes(b"test-weights")
            inventory = discover_weight_files(root)
            self.assertEqual(inventory[0]["path"], "model.safetensors")
            self.assertEqual(verify_weight_files(root, inventory)["verified"], True)
            (root / "model.safetensors").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "inventory_mismatch"):
                verify_weight_files(root, inventory)

    def test_sharded_index_inventory(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "model-00001-of-00002.safetensors").write_bytes(b"a")
            (root / "model-00002-of-00002.safetensors").write_bytes(b"b")
            (root / "model.safetensors.index.json").write_text(json.dumps({
                "weight_map": {"a": "model-00001-of-00002.safetensors",
                               "b": "model-00002-of-00002.safetensors"}
            }))
            self.assertEqual(len(discover_weight_files(root)), 2)

    def test_missing_weights_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            with self.assertRaisesRegex(ValueError, "no_supported_model_weight_files"):
                discover_weight_files(directory)


if __name__ == "__main__":
    unittest.main()
