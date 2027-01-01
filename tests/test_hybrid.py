import unittest

from supy_ai.hybrid import HybridRouter, OpenAICompatibleProvider


class FakeProvider:
    def __init__(self, name, ready=True, failure=None):
        self.name = name
        self.ready = ready
        self.failure = failure
        self.calls = 0
        self.last_messages = None

    def generate(self, messages, **kwargs):
        self.calls += 1
        self.last_messages = messages
        if self.failure:
            raise RuntimeError(self.failure)
        return self.name + " response"


class HybridRouterTests(unittest.TestCase):
    def setUp(self):
        self.local = FakeProvider("local")
        self.online = FakeProvider("online")
        self.router = HybridRouter(self.local, self.online)
        self.messages = [{"role": "user", "content": "hello"}]

    def test_auto_prefers_local_and_never_calls_online(self):
        text, provider = self.router.generate(self.messages, mode="auto")
        self.assertEqual((text, provider), ("local response", "local"))
        self.assertEqual(self.online.calls, 0)

    def test_online_requires_explicit_consent(self):
        with self.assertRaisesRegex(PermissionError, "remote_data_consent_required"):
            self.router.generate(self.messages, mode="online")
        self.assertEqual(self.online.calls, 0)

    def test_auto_fallback_requires_consent(self):
        self.local.failure = "local model unavailable"
        with self.assertRaisesRegex(RuntimeError, "local model unavailable"):
            self.router.generate(self.messages, mode="auto")
        self.assertEqual(self.online.calls, 0)
        text, provider = self.router.generate(self.messages, mode="auto", allow_remote_data=True)
        self.assertEqual((text, provider), ("online response", "online"))

    def test_auto_uses_online_only_when_local_unavailable_and_consented(self):
        self.local.ready = False
        with self.assertRaisesRegex(RuntimeError, "remote_consent_required"):
            self.router.generate(self.messages, mode="auto")
        text, provider = self.router.generate(self.messages, mode="auto", allow_remote_data=True)
        self.assertEqual((text, provider), ("online response", "online"))

    def test_online_provider_requires_secure_transport(self):
        with self.assertRaisesRegex(ValueError, "requires_https"):
            OpenAICompatibleProvider("http://example.com/v1", "secret", "model")
        provider = OpenAICompatibleProvider("http://127.0.0.1:8000/v1", "secret", "model")
        self.assertTrue(provider.ready)

    def test_remote_fallback_uses_separately_authorized_message_set(self):
        self.local.failure = "local model unavailable"
        private_context = self.messages + [{"role": "system", "content": "private local notes"}]
        text, provider = self.router.generate(
            private_context,
            remote_messages=self.messages,
            mode="auto",
            allow_remote_data=True,
        )
        self.assertEqual((text, provider), ("online response", "online"))
        self.assertEqual(self.online.last_messages, self.messages)

    def test_local_mode_never_falls_back(self):
        self.local.ready = False
        with self.assertRaisesRegex(RuntimeError, "local_provider_not_ready"):
            self.router.generate(self.messages, mode="local", allow_remote_data=True)
        self.assertEqual(self.online.calls, 0)


if __name__ == "__main__":
    unittest.main()
