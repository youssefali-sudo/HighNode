"""Small standard-library HTTP transport for the HighNode chat API."""
from __future__ import annotations
import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen
from .protocol import validate_chat_request

MAX_ERROR_BODY_BYTES = 8_192
MAX_RESPONSE_BODY_BYTES = 16 * 1024 * 1024

class HighNodeAPIError(Exception):
    """An HTTP error returned by the HighNode API."""
    def __init__(self, status_code: int, response_body: str):
        super().__init__("highnode_api_request_failed")
        self.status_code = status_code
        self.response_body = response_body

class HighNodeClient:
    """OpenAI-compatible HTTP client; it does not execute tools or local code."""
    def __init__(self, base_url: str, api_key: str | None = None, timeout: float = 30.0) -> None:
        normalized = base_url.strip().rstrip("/")
        parsed = urlsplit(normalized)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.query or parsed.fragment:
            raise ValueError("base_url_must_be_http_or_https")
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0 < timeout <= 300:
            raise ValueError("timeout_out_of_range")
        self._base_url, self._api_key, self._timeout = normalized, api_key, float(timeout)

    def create_chat_completion(self, request: dict) -> dict:
        errors = validate_chat_request(request)
        if errors:
            raise ValueError("invalid_chat_request:" + ",".join(errors))
        payload = json.dumps(request, ensure_ascii=False, allow_nan=False).encode("utf-8")
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        http_request = Request(self._base_url + "/v1/chat/completions", data=payload, headers=headers, method="POST")
        try:
            with urlopen(http_request, timeout=self._timeout) as response:
                body = response.read(MAX_RESPONSE_BODY_BYTES + 1)
        except HTTPError as error:
            try:
                body = error.read(MAX_ERROR_BODY_BYTES)
            finally:
                error.close()
            raise HighNodeAPIError(error.code, body.decode("utf-8", errors="replace")) from None
        except (URLError, TimeoutError, OSError) as error:
            if isinstance(error, TimeoutError) or isinstance(getattr(error, "reason", None), TimeoutError):
                raise TimeoutError("highnode_api_timeout") from None
            raise ConnectionError("highnode_api_transport_error") from error
        if len(body) > MAX_RESPONSE_BODY_BYTES:
            raise ValueError("highnode_api_response_too_large")
        try:
            result = json.loads(body)
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise ValueError("highnode_api_invalid_json_response") from None
        if not isinstance(result, dict):
            raise ValueError("highnode_api_invalid_json_response")
        return result
