"""Strict, deterministic encoding helpers for HighNode security payloads."""
from __future__ import annotations

import base64
import json
import re
from typing import Any

_B64URL = re.compile(r"^[A-Za-z0-9_-]*$")


def encode_base64url(data: bytes) -> str:
    """Encode bytes as canonical unpadded URL-safe Base64."""
    if not isinstance(data, bytes):
        raise TypeError("data_must_be_bytes")
    return base64.urlsafe_b64encode(data).decode("ascii").rstrip("=")


def decode_base64url(value: str, *, max_decoded_bytes: int = 25_000_000) -> bytes:
    """Decode canonical unpadded URL-safe Base64 with strict alphabet and size checks."""
    if not isinstance(value, str) or not _B64URL.fullmatch(value):
        raise ValueError("invalid_base64url")
    if len(value) % 4 == 1:
        raise ValueError("invalid_base64url_length")
    estimated_size = (len(value) * 3) // 4
    if estimated_size > max_decoded_bytes:
        raise ValueError("decoded_payload_too_large")
    padded = value + ("=" * ((-len(value)) % 4))
    try:
        decoded = base64.b64decode(padded.encode("ascii"), altchars=b"-_", validate=True)
    except (ValueError, UnicodeEncodeError) as exc:
        raise ValueError("invalid_base64url") from exc
    if encode_base64url(decoded) != value:
        raise ValueError("noncanonical_base64url")
    return decoded


def canonical_json_bytes(value: Any) -> bytes:
    """Serialize JSON deterministically as UTF-8; reject NaN and infinity."""
    try:
        return json.dumps(
            value,
            ensure_ascii=False,
            sort_keys=True,
            separators=(",", ":"),
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ValueError("value_is_not_canonical_json") from exc
