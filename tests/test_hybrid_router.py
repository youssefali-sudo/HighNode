import unittest

from supy_ai.hybrid import HybridRouter


class FakeProvider:
    def __init__(self, name, *, ready=True, result="ok", error=None):
        self.name = name
        self.ready = ready
        self.result = result
        self.error = error
        self.calls = []

    def generate(self, messages, *, max_tokens, temperature, top_p):
        self.calls.append(messages)
        if self.error:
            raise self.error
        return self.result


class HybridRouterTests(unittest.TestCase):
    def setUp(self):
        self.local = FakeProvider("local-provider", result="local answer")
        self.online = FakeProvider("online-provider", result="online answer")
        self.router = HybridRouter(self.local, self.online)
        self.messages = [{"role": "user", "content": "private prompt"}]
        self.remote_messages = [{"role": "user", "content": "consented prompt"}]
        self.options = {
            "max_tokens": 32,
            "temperature": 0.0,
            "top_p": 1.0,
        }

    def test_local_mode_never_calls_online_even_with_remote_consent(self):
        result = self.router.generate(
            self.messages, mode="local", allow_remote_data=True,
            remote_messages=self.remote_messages, **self.options
        )
        self.assertEqual(result, ("local answer", "local-provider"))
        self.assertEqual(len(self.local.calls), 1)
        self.assertEqual(self.online.calls, [])

    def test_local_mode_fails_closed_when_local_is_unavailable(self):
        self.local.ready = False
        with self.assertRaisesRegex(RuntimeError, "local_provider_not_ready"):
            self.router.generate(
                self.messages, mode="local", allow_remote_data=True,
                remote_messages=self.remote_messages, **self.options
            )
        self.assertEqual(self.online.calls, [])

    def test_online_mode_requires_explicit_consent(self):
        with self.assertRaises(PermissionError):
            self.router.generate(
                self.messages, mode="online", allow_remote_data=False,
                remote_messages=self.remote_messages, **self.options
            )
        self.assertEqual(self.online.calls, [])

    def test_online_mode_uses_only_remote_payload_after_consent(self):
        result = self.router.generate(
            self.messages, mode="online", allow_remote_data=True,
            remote_messages=self.remote_messages, **self.options
        )
        self.assertEqual(result, ("online answer", "online-provider"))
        self.assertEqual(self.online.calls, [self.remote_messages])
        self.assertEqual(self.local.calls, [])

    def test_auto_prefers_local_without_sending_anything_online(self):
        result = self.router.generate(
            self.messages, mode="auto", allow_remote_data=False,
            remote_messages=self.remote_messages, **self.options
        )
        self.assertEqual(result, ("local answer", "local-provider"))
        self.assertEqual(self.online.calls, [])

    def test_auto_falls_back_only_after_consent_and_local_runtime_failure(self):
        self.local.error = RuntimeError("local inference failed")
        with self.assertRaisesRegex(RuntimeError, "local inference failed"):
            self.router.generate(
                self.messages, mode="auto", allow_remote_data=False,
                remote_messages=self.remote_messages, **self.options
            )
        self.assertEqual(self.online.calls, [])

        result = self.router.generate(
            self.messages, mode="auto", allow_remote_data=True,
            remote_messages=self.remote_messages, **self.options
        )
        self.assertEqual(result, ("online answer", "online-provider"))
        self.assertEqual(self.online.calls, [self.remote_messages])

    def test_auto_uses_remote_when_local_is_not_ready_only_with_consent(self):
        self.local.ready = False
        with self.assertRaisesRegex(RuntimeError, "local_provider_not_ready_remote_consent_required"):
            self.router.generate(
                self.messages, mode="auto", allow_remote_data=False,
                remote_messages=self.remote_messages, **self.options
            )
        self.assertEqual(self.online.calls, [])

        result = self.router.generate(
            self.messages, mode="auto", allow_remote_data=True,
            remote_messages=self.remote_messages, **self.options
        )
        self.assertEqual(result, ("online answer", "online-provider"))
        self.assertEqual(self.online.calls, [self.remote_messages])

    def test_invalid_mode_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid_provider_mode"):
            self.router.generate(self.messages, mode="automatic", **self.options)
        self.assertEqual(self.local.calls, [])
        self.assertEqual(self.online.calls, [])


if __name__ == "__main__":
    unittest.main()
