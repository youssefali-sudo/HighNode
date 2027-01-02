import unittest
from unittest.mock import patch

import api.app as api_module


class ApiContractTests(unittest.TestCase):
    def test_openai_compatible_model_field_is_accepted(self):
        request = api_module.ChatRequest(
            model="highnode-n1",
            messages=[{"role": "user", "content": "hello"}],
        )
        self.assertEqual(request.model, "highnode-n1")

    def test_model_identifier_defaults_for_simple_clients(self):
        request = api_module.ChatRequest(
            messages=[{"role": "user", "content": "hello"}],
        )
        self.assertEqual(request.model, "highnode-n1")

    def test_model_list_requires_auth_and_returns_stable_id(self):
        with patch.object(api_module, "require_api_key") as auth:
            response = api_module.list_models(authorization="Bearer test")
        auth.assert_called_once_with("Bearer test")
        self.assertEqual(response["data"][0]["id"], "highnode-n1")

    def test_multiple_individual_api_keys_are_accepted(self):
        with patch.dict("os.environ", {"HighNode_AI_API_KEYS": "key-one,key-two"}, clear=True):
            api_module.require_api_key("Bearer key-two")

    def test_unknown_api_key_is_rejected(self):
        from unittest.mock import patch
        with patch.dict("os.environ", {"HighNode_AI_API_KEYS": "key-one,key-two"}, clear=True):
            with self.assertRaisesRegex(api_module.HTTPException, "invalid_api_credentials"):
                api_module.require_api_key("Bearer not-a-key")

    def test_non_ascii_api_key_is_rejected_without_server_error(self):
        with patch.dict("os.environ", {"HighNode_AI_API_KEYS": "key-one"}, clear=True):
            with self.assertRaisesRegex(api_module.HTTPException, "invalid_api_credentials"):
                api_module.require_api_key("Bearer مفتاح")

    def test_unknown_model_is_rejected_before_generation(self):
        request = api_module.ChatRequest(
            model="not-a-highnode-model",
            messages=[{"role": "user", "content": "hello"}],
        )
        with patch.object(api_module, "require_api_key"):
            with self.assertRaisesRegex(api_module.HTTPException, "model_not_found"):
                api_module.chat_completions(request, authorization="Bearer test")


if __name__ == "__main__":
    unittest.main()
