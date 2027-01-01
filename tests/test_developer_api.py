import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import app as app_module


class DeveloperApiTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "project"
        self.root.mkdir()
        (self.root / "billing.py").write_text(
            "def calculate_invoice(tax, total):\n    return tax + total\n",
            encoding="utf-8",
        )
        (self.root / ".env").write_text("TOKEN=never-index-this", encoding="utf-8")
        self.database = Path(self.temp.name) / "knowledge.sqlite3"
        self.environment = patch.dict(os.environ, {
            "HighNode_AI_API_KEY": "test-developer-api-key",
            "HighNode_AI_WORKSPACE_ROOT": str(self.root),
            "HighNode_AI_KNOWLEDGE_DB": str(self.database),
            "HighNode_AI_AUTO_LOAD": "false",
        })
        self.environment.start()
        app_module._developer_workspace = None
        app_module._knowledge_store = None
        self.client = TestClient(app_module.app)

    def tearDown(self):
        self.client.close()
        app_module._developer_workspace = None
        app_module._knowledge_store = None
        self.environment.stop()
        self.temp.cleanup()

    @property
    def headers(self):
        return {"Authorization": "Bearer test-developer-api-key"}

    def test_workspace_endpoints_are_authenticated(self):
        response = self.client.get("/v1/developer/files")
        self.assertEqual(response.status_code, 401)
        status = self.client.get("/v1/developer/workspace", headers=self.headers)
        self.assertEqual(status.status_code, 200)
        self.assertTrue(status.json()["read_only"])
        self.assertFalse(status.json()["execution_enabled"])

    def test_index_search_and_read_are_scoped_to_configured_root(self):
        indexed = self.client.post("/v1/developer/index", headers=self.headers)
        self.assertEqual(indexed.status_code, 200)
        self.assertEqual(indexed.json()["indexed_files"], 1)

        search = self.client.post(
            "/v1/developer/search",
            headers=self.headers,
            json={"query": "calculate_invoice tax", "limit": 5},
        )
        self.assertEqual(search.status_code, 200)
        self.assertGreaterEqual(search.json()["count"], 1)
        self.assertIn("billing.py", search.json()["results"][0]["title"])

        read = self.client.post(
            "/v1/developer/read",
            headers=self.headers,
            json={"path": "billing.py"},
        )
        self.assertEqual(read.status_code, 200)
        self.assertIn("calculate_invoice", read.json()["content"])
        self.assertFalse(read.json()["execution_enabled"])

    def test_read_endpoint_rejects_traversal_and_secrets(self):
        traversal = self.client.post(
            "/v1/developer/read",
            headers=self.headers,
            json={"path": "../outside.py"},
        )
        self.assertEqual(traversal.status_code, 403)
        secret = self.client.post(
            "/v1/developer/read",
            headers=self.headers,
            json={"path": ".env"},
        )
        self.assertEqual(secret.status_code, 403)


if __name__ == "__main__":
    unittest.main()
