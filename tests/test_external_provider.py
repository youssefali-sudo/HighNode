import json
import os
import unittest
from unittest.mock import patch

from api.external_provider import ExternalProviderError, external_provider_configured, generate_external_chat


class ExternalProviderTests(unittest.TestCase):
    def test_requires_all_external_settings(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(external_provider_configured())
            with self.assertRaisesRegex(ExternalProviderError, "external_provider_not_configured"):
                generate_external_chat([{"role": "user", "content": "hello"}], 32, 0.2, 0.9)

    def test_local_ollama_endpoint_needs_no_upstream_key(self):
        env = {"SUPY_AI_PROVIDER":"external","SUPY_AI_EXTERNAL_BASE_URL":"http://127.0.0.1:11434/v1","SUPY_AI_EXTERNAL_MODEL":"local-model"}
        with patch.dict(os.environ, env, clear=True):
            self.assertTrue(external_provider_configured())

    def test_rejects_insecure_non_local_endpoint(self):
        env = {"SUPY_AI_PROVIDER":"external","SUPY_AI_EXTERNAL_BASE_URL":"http://api.example.com/v1","SUPY_AI_EXTERNAL_API_KEY":"test-secret","SUPY_AI_EXTERNAL_MODEL":"test-model"}
        with patch.dict(os.environ, env, clear=True):
            self.assertFalse(external_provider_configured())

    def test_remote_endpoint_requires_key(self):
        env = {"SUPY_AI_PROVIDER":"external","SUPY_AI_EXTERNAL_BASE_URL":"https://provider.example/v1","SUPY_AI_EXTERNAL_MODEL":"test-model"}
        with patch.dict(os.environ, env, clear=True):
            self.assertFalse(external_provider_configured())

    def test_openai_mode_requires_server_secret_and_model(self):
        with patch.dict(os.environ, {"SUPY_AI_PROVIDER":"openai","OPENAI_API_KEY":"server-secret","OPENAI_MODEL":"configured-model"}, clear=True):
            self.assertTrue(external_provider_configured())
        with patch.dict(os.environ, {"SUPY_AI_PROVIDER":"openai","OPENAI_API_KEY":"server-secret"}, clear=True):
            self.assertFalse(external_provider_configured())

    def test_parses_openai_compatible_response_and_uses_openai_endpoint(self):
        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, *_args): return False
            def read(self, _limit):
                return json.dumps({"choices":[{"message":{"content":"  مرحباً  "}}]}).encode()
        env={"SUPY_AI_PROVIDER":"openai","OPENAI_API_KEY":"test-secret","OPENAI_MODEL":"test-model"}
        with patch.dict(os.environ,env,clear=True), patch("api.external_provider.urlopen",return_value=FakeResponse()) as mocked:
            result=generate_external_chat([{"role":"user","content":"hello"}],32,0.2,0.9)
        self.assertEqual(result,"مرحباً")
        req=mocked.call_args.args[0]
        self.assertEqual(req.full_url,"https://api.openai.com/v1/chat/completions")
        self.assertEqual(req.get_header("Authorization"),"Bearer test-secret")

    def test_local_ollama_request_has_no_authorization_header(self):
        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self, *_args): return False
            def read(self, _limit): return json.dumps({"choices":[{"message":{"content":"local"}}]}).encode()
        env={"SUPY_AI_PROVIDER":"external","SUPY_AI_EXTERNAL_BASE_URL":"http://localhost:11434/v1","SUPY_AI_EXTERNAL_MODEL":"local-model"}
        with patch.dict(os.environ,env,clear=True), patch("api.external_provider.urlopen",return_value=FakeResponse()) as mocked:
            self.assertEqual(generate_external_chat([{"role":"user","content":"hi"}],32,0.2,0.9),"local")
        self.assertIsNone(mocked.call_args.args[0].get_header("Authorization"))


if __name__ == "__main__":
    unittest.main()
