import json
import tempfile
import unittest
from pathlib import Path

from training.corpus_catalog import build_catalog


class CorpusCatalogTests(unittest.TestCase):
    def make_registry(self, root, **overrides):
        row = {
            "messages": [
                {"role": "user", "content": "سؤال"},
                {"role": "assistant", "content": "إجابة"},
            ],
            "source": "fixture-source",
            "license": "CC0-1.0",
            "language": "ar",
            "split": "train",
        }
        (root / "data.jsonl").write_text(json.dumps(row, ensure_ascii=False) + "\n", encoding="utf-8")
        source = {
            "source_id": "fixture-source",
            "name": "HighNode synthetic fixture",
            "url": "https://example.org/dataset",
            "license": "CC0-1.0",
            "rights_reviewed": True,
            "training_allowed": True,
            "rights_basis": "original_synthetic",
            "consent_status": "not_applicable",
            "privacy_reviewed": True,
            "allowed_purposes": ["training", "evaluation", "research"],
            "redistribution_allowed": False,
            "retrieved_at": "2027-01-02T00:00:00Z",
            "path": "data.jsonl",
            "language": "ar",
            "domain": "general",
            "split": "train",
        }
        source.update(overrides)
        registry = {"format": "highnode_source_registry_v1", "sources": [source]}
        (root / "registry.json").write_text(json.dumps(registry), encoding="utf-8")
        return root / "registry.json"

    def test_builds_hash_verified_catalog_for_approved_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            registry = self.make_registry(root)
            result = build_catalog(registry, root / "catalog.json")
            self.assertEqual(result["source_count"], 1)
            self.assertEqual(result["record_count"], 1)
            self.assertEqual(len(result["sources"][0]["sha256"]), 64)

    def test_rejects_unreviewed_or_disallowed_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            registry = self.make_registry(root, rights_reviewed=False)
            with self.assertRaisesRegex(ValueError, "rights_gate_not_approved"):
                build_catalog(registry, root / "catalog.json")

    def test_rejects_record_metadata_mismatch(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            registry = self.make_registry(root, license="MIT")
            with self.assertRaisesRegex(ValueError, "record_license_mismatch"):
                build_catalog(registry, root / "catalog.json")

    def test_accepts_declared_multilingual_source(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            registry = self.make_registry(root, language="ar,en")
            row = {
                "messages": [
                    {"role": "user", "content": "What is 2 + 2?"},
                    {"role": "assistant", "content": "4"},
                ],
                "source": "fixture-source",
                "license": "CC0-1.0",
                "language": "en",
                "split": "train",
            }
            (root / "data.jsonl").write_text(json.dumps(row) + "\n", encoding="utf-8")
            result = build_catalog(registry, root / "catalog.json")
            self.assertEqual(result["record_count"], 1)

    def test_rejects_missing_training_purpose_and_unreviewed_privacy(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            registry = self.make_registry(root, allowed_purposes=["evaluation"])
            with self.assertRaisesRegex(ValueError, "training_purpose_not_explicitly_allowed"):
                build_catalog(registry, root / "catalog.json")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            registry = self.make_registry(root, privacy_reviewed=False)
            with self.assertRaisesRegex(ValueError, "privacy_review_required"):
                build_catalog(registry, root / "catalog.json")

    def test_rejects_malformed_rights_metadata_types(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            registry = self.make_registry(root, rights_basis=[])
            with self.assertRaisesRegex(ValueError, "invalid_rights_basis"):
                build_catalog(registry, root / "catalog.json")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            registry = self.make_registry(root, redistribution_allowed=1)
            with self.assertRaisesRegex(ValueError, "invalid_redistribution_flag"):
                build_catalog(registry, root / "catalog.json")

    def test_rejects_redistribution_permission_mismatch(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            registry = self.make_registry(root, redistribution_allowed=True)
            with self.assertRaisesRegex(ValueError, "redistribution_purpose_mismatch"):
                build_catalog(registry, root / "catalog.json")

    def test_rejects_path_escape(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            registry = self.make_registry(root, path="../outside.jsonl")
            with self.assertRaisesRegex(ValueError, "path_escapes"):
                build_catalog(registry, root / "catalog.json")


if __name__ == "__main__":
    unittest.main()
