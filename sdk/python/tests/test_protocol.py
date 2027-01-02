import math
import unittest

from highnode_protocol import validate_chat_request


class HighNodeProtocolTests(unittest.TestCase):
    def test_accepts_arabic_request(self):
        request = {"model": "highnode-n1", "messages": [{"role": "user", "content": "مرحبا"}]}
        self.assertEqual(validate_chat_request(request), [])

    def test_rejects_invalid_role_and_blank_content(self):
        request = {"model": "highnode-n1", "messages": [{"role": "tool", "content": "  "}]}
        errors = validate_chat_request(request)
        self.assertIn("messages[0].role_invalid", errors)
        self.assertIn("messages[0].content_required", errors)

    def test_rejects_non_finite_temperature(self):
        request = {"model": "highnode-n1", "messages": [{"role": "user", "content": "hello"}], "temperature": math.inf}
        self.assertIn("temperature_out_of_range", validate_chat_request(request))

    def test_rejects_boolean_token_limit(self):
        request = {"model": "highnode-n1", "messages": [{"role": "user", "content": "hello"}], "max_tokens": True}
        self.assertIn("max_tokens_out_of_range", validate_chat_request(request))

    def test_rejects_non_object(self):
        self.assertEqual(validate_chat_request(None), ["request_must_be_object"])


if __name__ == "__main__":
    unittest.main()
