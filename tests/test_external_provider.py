import json
import os
import unittest
from unittest.mock import patch

from api.external_provider import ExternalProviderError, external_provider_configured, generate_external_chat


class ExternalProviderTests(unittest.TestCase):
    def test_requires_all_environment_settings(self):
        with patch.dict(os.environ, {}, clear=True):
            self.assertFalse(external_provider_configured())
            with self.assertRaisesRegex(ExternalProviderError, "external_provider_not_configured"):
                generate_external_chat([{"role": "user", "content": "hello"}], 32, 0.2, 0.9)

    def test_rejects_insecure_non_local_endpoint(self):
        env = {
            "SUPY_AI_EXTERNAL_BASE_URL": "http://api.example.com/v1",
            "SUPY_AI_EXTERNAL_API_KEY": "test-secret",
            "SUPY_AI_EXTERNAL_MODEL": "test-model",
        }
        with patch.dict(os.environ, env, clear=True):
            with self.assertRaisesRegex(ExternalProviderError, "external_provider_requires_https"):
                generate_external_chat([{"role": "user", "content": "hello"}], 32, 0.2, 0.9)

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
        with patch.dict(os.environ, env, clear=True), patch("api.external_provider.urlopen", return_value=FakeResponse()):
            result = generate_external_chat([{"role": "user", "content": "hello"}], 32, 0.2, 0.9)
        self.assertEqual(result, "مرحباً")


if __name__ == "__main__":
    unittest.main()
