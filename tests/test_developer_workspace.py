import tempfile
import unittest
from pathlib import Path

from supy_ai.developer import DeveloperWorkspace
from supy_ai.knowledge import KnowledgeStore


class DeveloperWorkspaceTests(unittest.TestCase):
    def test_indexes_source_and_skips_secrets_and_dependencies(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            (root / "src").mkdir(parents=True)
            (root / "node_modules" / "lib").mkdir(parents=True)
            (root / "src" / "billing.py").write_text(
                "def parse_invoice(total, tax):\n    return total + tax\n",
                encoding="utf-8",
            )
            (root / ".env").write_text("TOKEN=do-not-index", encoding="utf-8")
            (root / "node_modules" / "lib" / "index.js").write_text(
                "function vendorCode() {}", encoding="utf-8"
            )
            store = KnowledgeStore(Path(directory) / "knowledge.sqlite3")
            workspace = DeveloperWorkspace(root, store)
            result = workspace.index_repository()
            self.assertEqual(result["indexed_files"], 1)
            second = workspace.index_repository()
            self.assertEqual(second["indexed_files"], 0)
            self.assertEqual(second["unchanged_files"], 1)
            self.assertTrue(result["read_only"])
            self.assertFalse(result["execution_enabled"])
            hits = workspace.search_code("parse_invoice tax")
            self.assertTrue(hits)
            self.assertIn("billing.py", hits[0].title)
            self.assertNotIn("TOKEN", " ".join(hit.text for hit in hits))

    def test_rejects_traversal_and_secret_files(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            root.mkdir()
            (root / "app.py").write_text("print('safe')", encoding="utf-8")
            (root / ".env").write_text("SECRET=x", encoding="utf-8")
            workspace = DeveloperWorkspace(root, KnowledgeStore(Path(directory) / "db.sqlite3"))
            with self.assertRaisesRegex(ValueError, "outside_root"):
                workspace.read_file("../outside.py")
            with self.assertRaisesRegex(ValueError, "sensitive_file_excluded"):
                workspace.read_file(".env")

    def test_enforces_file_size_limit(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / "repo"
            root.mkdir()
            (root / "large.py").write_text("x" * 300, encoding="utf-8")
            workspace = DeveloperWorkspace(
                root,
                KnowledgeStore(Path(directory) / "db.sqlite3"),
                max_file_bytes=200,
                max_total_bytes=200,
            )
            self.assertEqual(workspace.index_repository()["indexed_files"], 0)


if __name__ == "__main__":
    unittest.main()
