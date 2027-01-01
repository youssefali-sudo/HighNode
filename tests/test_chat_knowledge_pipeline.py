import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from api import app as app_module


class CapturingRouter:
    def __init__(self):
        self.messages = None
        self.remote_messages = None
        self.mode = None

    def generate(self, messages, *, mode, allow_remote_data, remote_messages,
                 max_tokens, temperature, top_p):
        self.messages = messages
        self.remote_messages = remote_messages
        self.mode = mode
        return "HighNode test response", "highnode-test-local"


class ChatKnowledgePipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database = Path(self.temp.name) / "knowledge.sqlite3"
        self.environment = patch.dict(os.environ, {
            "HighNode_AI_API_KEY": "test-chat-pipeline-key",
            "HighNode_AI_KNOWLEDGE_DB": str(self.database),
            "HighNode_AI_PROVIDER": "local",
            "HighNode_AI_AUTO_LOAD": "false",
        })
        self.environment.start()
        app_module._knowledge_store = None
        self.router = CapturingRouter()
        self.router_patch = patch.object(app_module, "get_hybrid_router", return_value=self.router)
        self.router_patch.start()
        store = app_module.get_knowledge_store()
        store.index_text(
            "Chlorophyll produces oxygen through photosynthesis in green plants.",
            title="Photosynthesis guide",
            source_name="fixture/photosynthesis-guide.txt",
            source_id="fixture-photosynthesis-guide",
            language="en",
        )
        self.client = TestClient(app_module.app)

    def tearDown(self):
        self.client.close()
        self.router_patch.stop()
        app_module._knowledge_store = None
        self.environment.stop()
        self.temp.cleanup()

    @property
    def headers(self):
        return {"Authorization": "Bearer test-chat-pipeline-key"}

    def test_retrieval_context_reaches_local_model_messages(self):
        response = self.client.post(
            "/v1/chat/completions",
            headers=self.headers,
            json={
                "mode": "local",
                "messages": [{"role": "user", "content": "find chlorophyll produces oxygen"}],
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("SUSU666:", self.router.messages[0]["content"])
        self.assertIn("Chlorophyll produces oxygen through photosynthesis", self.router.messages[0]["content"])
        self.assertGreaterEqual(len(response.json()["knowledge_sources"]), 1)
        self.assertEqual(response.json()["routing"]["intent"], "retrieval")
        self.assertGreaterEqual(response.json()["routing"]["retrieval_hits"], 1)
        self.assertEqual(response.json()["choices"][0]["message"]["content"], "HighNode test response")

    def test_remote_payload_excludes_local_knowledge_without_explicit_consent(self):
        response = self.client.post(
            "/v1/chat/completions",
            headers=self.headers,
            json={
                "mode": "online",
                "allow_remote_data": True,
                "allow_remote_knowledge": False,
                "messages": [{"role": "user", "content": "find chlorophyll produces oxygen"}],
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn("SUSU666:", self.router.messages[0]["content"])
        self.assertNotIn("SUSU666:", self.router.remote_messages[0]["content"])
        self.assertEqual(self.router.mode, "online")
        self.assertEqual(response.json()["routing"]["provider"], "highnode-test-local")


if __name__ == "__main__":
    unittest.main()
