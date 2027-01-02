"""SESU444 versioned encryption and manifest-signing helpers.

Uses AES-256-GCM, Argon2id and Ed25519 from maintained cryptographic packages.
This module does not manage platform keystores or claim protection from a
compromised device; callers must protect passwords and signing private keys.
"""
from __future__ import annotations

import base64
import json
import secrets
from typing import Any

_KDF_TIME_COST = 3
_KDF_MEMORY_KIB = 65_536
_KDF_PARALLELISM = 2
_KEY_BYTES = 32
_SALT_BYTES = 16
_NONCE_BYTES = 12
_MAX_ENVELOPE_BYTES = 25_000_000
_ED25519_KEY_AAD = b"HighNode:SESU444:Ed25519-private-key:v1"
_ENVELOPE_KEYS = {
    "format", "version", "algorithm", "kdf", "kdf_parameters",
    "salt", "nonce", "ciphertext",
}


def _crypto():
    try:
        from argon2.low_level import Type, hash_secret_raw
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError as exc:
        raise RuntimeError("SESU444 requires the optional 'security' dependencies") from exc
    return Type, hash_secret_raw, AESGCM


def _derive_key(password: str, salt: bytes) -> bytes:
    if not isinstance(password, str) or not password:
        raise ValueError("password_is_required")
    Type, hash_secret_raw, _ = _crypto()
    return hash_secret_raw(
        secret=password.encode("utf-8"),
        salt=salt,
        time_cost=_KDF_TIME_COST,
        memory_cost=_KDF_MEMORY_KIB,
        parallelism=_KDF_PARALLELISM,
        hash_len=_KEY_BYTES,
        type=Type.ID,
    )


def _b64(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode("ascii")


def _unb64(value: Any, field: str) -> bytes:
    if not isinstance(value, str):
        raise ValueError(f"invalid_envelope_{field}")
    try:
        raw = value.encode("ascii")
        decoded = base64.b64decode(raw, altchars=b"-_", validate=True)
        if _b64(decoded) != value:
            raise ValueError
        return decoded
    except (ValueError, UnicodeEncodeError) as exc:
        raise ValueError(f"invalid_envelope_{field}") from exc


def _reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate_json_key")
        result[key] = value
    return result


def _parse_json_object(data: bytes, *, max_bytes: int) -> dict[str, Any]:
    if not isinstance(data, bytes) or len(data) > max_bytes:
        raise ValueError("invalid_envelope_size")
    try:
        value = json.loads(
            data.decode("utf-8"),
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=lambda _value: (_ for _ in ()).throw(ValueError("invalid_json_constant")),
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid_envelope_json") from exc
    if not isinstance(value, dict):
        raise ValueError("invalid_envelope")
    return value


def encrypt_bytes(plaintext: bytes, password: str, *, associated_data: bytes = b"") -> bytes:
    """Return a UTF-8 JSON envelope containing authenticated ciphertext."""
    if not isinstance(plaintext, bytes):
        raise TypeError("plaintext_must_be_bytes")
    if not isinstance(associated_data, bytes):
        raise TypeError("associated_data_must_be_bytes")
    _, _, AESGCM = _crypto()
    salt = secrets.token_bytes(_SALT_BYTES)
    nonce = secrets.token_bytes(_NONCE_BYTES)
    key = _derive_key(password, salt)
    ciphertext = AESGCM(key).encrypt(nonce, plaintext, associated_data)
    envelope = {
        "format": "SESU444",
        "version": 1,
        "algorithm": "AES-256-GCM",
        "kdf": "Argon2id",
        "kdf_parameters": {
            "time_cost": _KDF_TIME_COST,
            "memory_cost_kib": _KDF_MEMORY_KIB,
            "parallelism": _KDF_PARALLELISM,
        },
        "salt": _b64(salt),
        "nonce": _b64(nonce),
        "ciphertext": _b64(ciphertext),
    }
    return json.dumps(envelope, separators=(",", ":"), sort_keys=True).encode("utf-8")


def decrypt_bytes(envelope_bytes: bytes, password: str, *, associated_data: bytes = b"") -> bytes:
    """Authenticate and decrypt a SESU444 v1 envelope."""
    if not isinstance(associated_data, bytes):
        raise TypeError("associated_data_must_be_bytes")
    envelope = _parse_json_object(envelope_bytes, max_bytes=_MAX_ENVELOPE_BYTES)
    if set(envelope) != _ENVELOPE_KEYS:
        raise ValueError("invalid_envelope_fields")
    if (
        envelope.get("format") != "SESU444"
        or type(envelope.get("version")) is not int or envelope.get("version") != 1
        or envelope.get("algorithm") != "AES-256-GCM"
        or envelope.get("kdf") != "Argon2id"
        or envelope.get("kdf_parameters") != {
            "time_cost": _KDF_TIME_COST,
            "memory_cost_kib": _KDF_MEMORY_KIB,
            "parallelism": _KDF_PARALLELISM,
        }
    ):
        raise ValueError("unsupported_envelope_parameters")

    salt = _unb64(envelope.get("salt"), "salt")
    nonce = _unb64(envelope.get("nonce"), "nonce")
    ciphertext = _unb64(envelope.get("ciphertext"), "ciphertext")
    if len(salt) != _SALT_BYTES or len(nonce) != _NONCE_BYTES or len(ciphertext) < 16:
        raise ValueError("invalid_envelope_lengths")

    _, _, AESGCM = _crypto()
    from cryptography.exceptions import InvalidTag
    key = _derive_key(password, salt)
    try:
        return AESGCM(key).decrypt(nonce, ciphertext, associated_data)
    except InvalidTag as exc:
        raise ValueError("authentication_failed") from exc


def generate_signing_keypair() -> tuple[bytes, bytes]:
    """Generate raw Ed25519 private/public keys; protect the private key externally."""
    try:
        from cryptography.hazmat.primitives import serialization
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    except ImportError as exc:
        raise RuntimeError("SESU444 requires the optional 'security' dependencies") from exc
    private_key = Ed25519PrivateKey.generate()
    private_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_bytes = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return private_bytes, public_bytes


def protect_ed25519_private_key(private_key: bytes, password: str) -> bytes:
    """Password-protect a raw Ed25519 private key before storing or exporting it."""
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        Ed25519PrivateKey.from_private_bytes(private_key)
    except ImportError as exc:
        raise RuntimeError("SESU444 requires the optional 'security' dependencies") from exc
    except (TypeError, ValueError) as exc:
        raise ValueError("invalid_ed25519_private_key") from exc
    encrypted = encrypt_bytes(private_key, password, associated_data=_ED25519_KEY_AAD)
    wrapper = {
        "format": "SESU444-KEY",
        "version": 1,
        "key_type": "Ed25519",
        "payload": _b64(encrypted),
    }
    return json.dumps(wrapper, separators=(",", ":"), sort_keys=True).encode("utf-8")


def unprotect_ed25519_private_key(protected_key: bytes, password: str) -> bytes:
    """Recover and validate an Ed25519 private key from a SESU444 key wrapper."""
    wrapper = _parse_json_object(protected_key, max_bytes=1_000_000)
    if (
        set(wrapper) != {"format", "version", "key_type", "payload"}
        or wrapper.get("format") != "SESU444-KEY"
        or type(wrapper.get("version")) is not int or wrapper.get("version") != 1
        or wrapper.get("key_type") != "Ed25519"
    ):
        raise ValueError("unsupported_protected_key")
    encrypted = _unb64(wrapper.get("payload"), "payload")
    private_key = decrypt_bytes(encrypted, password, associated_data=_ED25519_KEY_AAD)
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        Ed25519PrivateKey.from_private_bytes(private_key)
    except ImportError as exc:
        raise RuntimeError("SESU444 requires the optional 'security' dependencies") from exc
    except (TypeError, ValueError) as exc:
        raise ValueError("invalid_ed25519_private_key") from exc
    return private_key


def sign_manifest(private_key: bytes, manifest: bytes) -> bytes:
    """Sign exact manifest bytes with an Ed25519 private key."""
    if not isinstance(manifest, bytes):
        raise TypeError("manifest_must_be_bytes")
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        return Ed25519PrivateKey.from_private_bytes(private_key).sign(manifest)
    except ImportError as exc:
        raise RuntimeError("SESU444 requires the optional 'security' dependencies") from exc


def verify_manifest(public_key: bytes, manifest: bytes, signature: bytes) -> bool:
    """Return False for invalid signatures or malformed public-key material."""
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
        Ed25519PublicKey.from_public_bytes(public_key).verify(signature, manifest)
        return True
    except ImportError as exc:
        raise RuntimeError("SESU444 requires the optional 'security' dependencies") from exc
    except (ValueError, InvalidSignature):
        return False
