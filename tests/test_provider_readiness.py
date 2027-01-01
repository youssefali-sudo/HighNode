import os
import unittest
from unittest.mock import patch

import api.app as api_module


class FakeProvider:
    def __init__(self, ready):
        self.ready = ready


class FakeRouter:
    def __init__(self, local=True, online=False):
        self.local = FakeProvider(local) if local is not None else None
        self.online = FakeProvider(online) if online is not None else None


class ProviderReadinessTests(unittest.TestCase):
    def test_default_mode_uses_environment(self):
        with patch.dict(os.environ, {"SUPY_AI_PROVIDER": "local"}):
            with patch.object(api_module, "get_hybrid_router", return_value=FakeRouter(local=True)):
                self.assertTrue(api_module.provider_ready())

    def test_explicit_online_mode_checks_online_provider(self):
        with patch.object(api_module, "get_hybrid_router", return_value=FakeRouter(local=True, online=True)):
            self.assertTrue(api_module.provider_ready("online"))
            self.assertFalse(api_module.provider_ready("invalid"))

    def test_auto_mode_is_ready_if_either_provider_is_ready(self):
        with patch.object(api_module, "get_hybrid_router", return_value=FakeRouter(local=False, online=True)):
            self.assertTrue(api_module.provider_ready("auto"))

    def test_invalid_environment_mode_is_not_ready(self):
        with patch.dict(os.environ, {"SUPY_AI_PROVIDER": "unknown"}):
            self.assertFalse(api_module.provider_ready())


if __name__ == "__main__":
    unittest.main()
