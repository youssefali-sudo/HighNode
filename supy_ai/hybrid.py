"""Hybrid provider routing with an explicit remote-data consent boundary."""
from __future__ import annotations

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class LocalModelProvider:
    """Adapter around the existing native SUPY checkpoint runtime."""

    name = "highnode-local"

    def __init__(self, runtime: Any) -> None:
        self.runtime = runtime

    @property
    def ready(self) -> bool:
        return bool(getattr(self.runtime, "loaded", False))

    def generate(self, messages: list[dict[str, str]], *, max_tokens: int, temperature: float, top_p: float) -> str:
        if not self.ready:
            raise RuntimeError("local_provider_not_ready")
        return self.runtime.generate_messages(messages, max_tokens, temperature, top_p)


class OpenAICompatibleProvider:
    """Optional OpenAI-compatible endpoint; credentials remain server-side."""

    name = "online-compatible"

    def __init__(self, base_url: str, api_key: str, model: str, *, timeout: float = 60.0) -> None:
        parsed = urlparse(base_url)
        local_hosts = {"localhost", "127.0.0.1", "::1"}
        if parsed.scheme != "https" and not (parsed.scheme == "http" and parsed.hostname in local_hosts):
            raise ValueError("online_provider_requires_https")
        if not parsed.netloc or parsed.username or parsed.password or parsed.query or parsed.fragment or not api_key or not model:
            raise ValueError("online_provider_configuration_incomplete")
        if timeout <= 0 or timeout > 180:
            raise ValueError("invalid_online_provider_timeout")
        self.endpoint = base_url.rstrip("/") + "/chat/completions"
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    @property
    def ready(self) -> bool:
        return True

    def generate(self, messages: list[dict[str, str]], *, max_tokens: int, temperature: float, top_p: float) -> str:
        payload = json.dumps({
            "model": self.model,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "top_p": top_p,
        }).encode("utf-8")
        request = Request(
            self.endpoint,
            data=payload,
            headers={
                "Authorization": "Bearer " + self.api_key,
                "Content-Type": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise RuntimeError("online_provider_request_failed") from exc

        try:
            content = result["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as exc:
            raise RuntimeError("online_provider_invalid_response") from exc
        if not isinstance(content, str):
            raise RuntimeError("online_provider_invalid_response")
        return content


class HybridRouter:
    """Route requests without ever silently sending private messages online."""

    def __init__(self, local: LocalModelProvider | None, online: OpenAICompatibleProvider | None) -> None:
        self.local = local
        self.online = online

    @staticmethod
    def _run(provider: Any, messages: list[dict[str, str]], *, max_tokens: int, temperature: float, top_p: float) -> str:
        return provider.generate(messages, max_tokens=max_tokens, temperature=temperature, top_p=top_p)

    def generate(
        self,
        messages: list[dict[str, str]],
        *,
        mode: str = "local",
        allow_remote_data: bool = False,
        remote_messages: list[dict[str, str]] | None = None,
        max_tokens: int = 256,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ) -> tuple[str, str]:
        if mode not in {"local", "online", "auto"}:
            raise ValueError("invalid_provider_mode")

        local_ready = self.local is not None and self.local.ready
        online_ready = self.online is not None and self.online.ready
        remote_payload = remote_messages if remote_messages is not None else messages

        if mode == "local":
            if not local_ready:
                raise RuntimeError("local_provider_not_ready")
            return self._run(self.local, messages, max_tokens=max_tokens, temperature=temperature, top_p=top_p), self.local.name

        if mode == "online":
            if not allow_remote_data:
                raise PermissionError("remote_data_consent_required")
            if not online_ready:
                raise RuntimeError("online_provider_not_configured")
            return self._run(self.online, remote_payload, max_tokens=max_tokens, temperature=temperature, top_p=top_p), self.online.name

        if local_ready:
            try:
                return self._run(self.local, messages, max_tokens=max_tokens, temperature=temperature, top_p=top_p), self.local.name
            except RuntimeError:
                if not (allow_remote_data and online_ready):
                    raise
        if allow_remote_data and online_ready:
            return self._run(self.online, remote_payload, max_tokens=max_tokens, temperature=temperature, top_p=top_p), self.online.name
        raise RuntimeError("local_provider_not_ready_remote_consent_required")
