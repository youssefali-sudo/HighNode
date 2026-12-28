"""Explicit OpenAI-compatible remote inference adapter.

Remote inference is opt-in via SUPY_AI_PROVIDER=external. Credentials are read
only from environment variables and are never returned by health endpoints.
Loopback endpoints (for example a local Ollama server) may omit an API key.
"""
import json
import os
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


class ExternalProviderError(RuntimeError):
    """Safe, user-facing external provider failure."""


def _endpoint_config():
    base_url = os.getenv("SUPY_AI_EXTERNAL_BASE_URL", "").strip().rstrip("/")
    api_key = os.getenv("SUPY_AI_EXTERNAL_API_KEY", "").strip()
    model = os.getenv("SUPY_AI_EXTERNAL_MODEL", "").strip()
    if not (base_url and model):
        return None

    parsed = urlparse(base_url)
    local_hosts = {"localhost", "127.0.0.1", "::1"}
    is_local = parsed.hostname in local_hosts
    if parsed.scheme != "https" and not (parsed.scheme == "http" and is_local):
        return None
    if parsed.username or parsed.password or parsed.query or parsed.fragment:
        return None
    if not is_local and not api_key:
        return None
    return base_url, api_key, model, is_local


def external_provider_configured() -> bool:
    return _endpoint_config() is not None


def generate_external_chat(messages, max_tokens: int, temperature: float, top_p: float) -> str:
    config = _endpoint_config()
    if config is None:
        raise ExternalProviderError("external_provider_not_configured")
    base_url, api_key, model, is_local = config

    endpoint = base_url if base_url.endswith("/chat/completions") else base_url + "/chat/completions"
    payload = json.dumps({
        "model": model,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
        "top_p": top_p,
        "stream": False,
    }).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
    }
    if api_key:
        headers["Authorization"] = "Bearer " + api_key
    request = Request(endpoint, data=payload, headers=headers, method="POST")
    try:
        with urlopen(request, timeout=45) as response:
            data = json.loads(response.read(2_000_000).decode("utf-8"))
    except HTTPError as exc:
        raise ExternalProviderError("external_provider_http_error") from exc
    except (URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ExternalProviderError("external_provider_unavailable") from exc

    try:
        content = data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise ExternalProviderError("external_provider_invalid_response") from exc
    if not isinstance(content, str) or not content.strip():
        raise ExternalProviderError("external_provider_empty_response")
    return content.strip()
