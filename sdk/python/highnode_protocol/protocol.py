"""Portable HighNode chat request validation contract."""

from dataclasses import dataclass
import math
from typing import Any

_ALLOWED_ROLES = {"system", "user", "assistant"}


@dataclass(frozen=True)
class ChatMessage:
    role: str
    content: str


@dataclass(frozen=True)
class ChatRequest:
    model: str
    messages: list[ChatMessage]
    temperature: float = 0
    max_tokens: int = 0


def validate_chat_request(request: Any) -> list[str]:
    """Return stable error identifiers; never sends requests or runs inference."""
    if not isinstance(request, dict):
        return ["request_must_be_object"]

    errors: list[str] = []
    model = request.get("model")
    if not isinstance(model, str) or not model.strip():
        errors.append("model_required")

    messages = request.get("messages")
    if not isinstance(messages, list) or not 1 <= len(messages) <= 256:
        errors.append("messages_count_invalid")
    else:
        for index, message in enumerate(messages):
            if not isinstance(message, dict) or message.get("role") not in _ALLOWED_ROLES:
                errors.append(f"messages[{index}].role_invalid")
            content = message.get("content") if isinstance(message, dict) else None
            if not isinstance(content, str) or not content.strip():
                errors.append(f"messages[{index}].content_required")

    temperature = request.get("temperature", 0)
    if (
        isinstance(temperature, bool)
        or not isinstance(temperature, (int, float))
        or not math.isfinite(temperature)
        or not 0 <= temperature <= 2
    ):
        errors.append("temperature_out_of_range")

    max_tokens = request.get("max_tokens", 0)
    if isinstance(max_tokens, bool) or not isinstance(max_tokens, int) or not 0 <= max_tokens <= 8192:
        errors.append("max_tokens_out_of_range")
    return errors
