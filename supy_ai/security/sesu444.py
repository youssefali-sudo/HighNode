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
        return base64.b64decode(value.encode("ascii"), altchars=b"-_", validate=True)
    except (ValueError, UnicodeEncodeError) as exc:
        raise ValueError(f"invalid_envelope_{field}") from exc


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
    if not isinstance(envelope_bytes, bytes) or len(envelope_bytes) > 25_000_000:
        raise ValueError("invalid_envelope_size")
    if not isinstance(associated_data, bytes):
        raise TypeError("associated_data_must_be_bytes")
    try:
        envelope = json.loads(envelope_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("invalid_envelope_json") from exc
    if not isinstance(envelope, dict):
        raise ValueError("invalid_envelope")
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
        # Do not reveal whether the password, nonce, ciphertext or AAD was wrong.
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
