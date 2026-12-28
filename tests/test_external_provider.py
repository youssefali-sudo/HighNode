import json
import os
import unittest
from unittest.mock import patch

from api.external_provider import ExternalProviderError, external_provider_configured, generate_external_chat


class ExternalProviderTests(unittest.TestCase):
    def test_requires_url_and_model(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(external_provider_configured())
            with self.assertRaisesRegex(ExternalProviderError, "external_provider_not_configured"):
                generate_external_chat([{"role": "user", "content": "hello"}], 32, 0.2, 0.9)

    def test_local_ollama_endpoint_needs_no_upstream_key(self):
        env = {
            "SUPY_AI_EXTERNAL_BASE_URL": "http://127.0.0.1:11434/v1",
            "SUPY_AI_EXTERNAL_MODEL": "local-model",
        }
        with patch.dict(os.environ, env, clear=True):
            self.assertTrue(external_provider_configured())

    def test_rejects_insecure_non_local_endpoint(self):
        env = {
            "SUPY_AI_EXTERNAL_BASE_URL": "http://api.example.com/v1",
            "SUPY_AI_EXTERNAL_API_KEY": "test-secret",
            "SUPY_AI_EXTERNAL_MODEL": "test-model",
        }
        with patch.dict(os.environ, env, clear=True):
            self.assertFalse(external_provider_configured())
            with self.assertRaisesRegex(ExternalProviderError, "external_provider_not_configured"):
                generate_external_chat([{"role": "user", "content": "hello"}], 32, 0.2, 0.9)

    def test_remote_endpoint_requires_key(self):
        env = {
            "SUPY_AI_EXTERNAL_BASE_URL": "https://provider.example/v1",
            "SUPY_AI_EXTERNAL_MODEL": "test-model",
        }
        with patch.dict(os.environ, env, clear=True):
            self.assertFalse(external_provider_configured())

    def test_rejects_url_credentials_and_query(self):
        for url in ("https://user:pass@provider.example/v1", "https://provider.example/v1?token=secret"):
            env = {
                "SUPY_AI_EXTERNAL_BASE_URL": url,
                "SUPY_AI_EXTERNAL_API_KEY": "test-secret",
                "SUPY_AI_EXTERNAL_MODEL": "test-model",
            }
            with patch.dict(os.environ, env, clear=True):
                self.assertFalse(external_provider_configured())

    def test_parses_openai_compatible_response(self):
        class FakeResponse:
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                return False
            def read(self, _limit):
                return json.dumps({"choices": [{"message": {"content": "  مرحباً  "}}]}).encode()

        env = {
            "SUPY_AI_EXTERNAL_BASE_URL": "https://provider.example/v1",
            "SUPY_AI_EXTERNAL_API_KEY": "test-secret",
            "SUPY_AI_EXTERNAL_MODEL": "test-model",
        }
        with patch.dict(os.environ, env, clear=True), patch("api.external_provider.urlopen", return_value=FakeResponse()) as mocked:
            result = generate_external_chat([{"role": "user", "content": "hello"}], 32, 0.2, 0.9)
        self.assertEqual(result, "مرحباً")
        self.assertEqual(mocked.call_args.kwargs["timeout"], 45)
        self.assertEqual(mocked.call_args.args[0].get_header("Authorization"), "Bearer test-secret")

    def test_local_request_does_not_send_fake_authorization(self):
        class FakeResponse:
            def __enter__(self):
                return self
            def __exit__(self, *_args):
                return False
            def read(self, _limit):
                return json.dumps({"choices": [{"message": {"content": "local reply"}}]}).encode()

        env = {
            "SUPY_AI_EXTERNAL_BASE_URL": "http://localhost:11434/v1",
            "SUPY_AI_EXTERNAL_MODEL": "local-model",
        }
        with patch.dict(os.environ, env, clear=True), patch("api.external_provider.urlopen", return_value=FakeResponse()) as mocked:
            self.assertEqual(generate_external_chat([{"role": "user", "content": "hello"}], 32, 0.2, 0.9), "local reply")
        self.assertIsNone(mocked.call_args.args[0].get_header("Authorization"))


if __name__ == "__main__":
    unittest.main()
