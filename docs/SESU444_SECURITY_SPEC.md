# SESU444 — Local Security Architecture

**Status: enhanced Python cryptographic helpers and automated tests; platform key storage and independent review remain pending. Not a certified cryptographic product.**

SESU444 is HighNode's security integration layer. It uses established cryptographic implementations; it does not invent a cipher or claim to be stronger than existing encryption.

## Cryptographic building blocks

- Authenticated encryption: AES-256-GCM from the maintained cryptography library.
- Password-based key derivation: Argon2id with explicit, versioned parameters (time cost 3, memory 64 MiB, parallelism 2).
- Public-key signatures: Ed25519 for signed manifests and update verification.
- Transport encryption for optional network features: TLS 1.3.
- Randomness: operating-system cryptographically secure random number generator.

Never reuse an AES-GCM nonce with the same key. The implementation creates a fresh random salt and nonce for every encryption operation.

## Implemented Python helpers

- supy_ai/security/sesu444.py: AES-256-GCM authenticated encryption, Argon2id derivation, associated-data binding, Ed25519 signatures, and password-protected Ed25519 private-key export/import.
- supy_ai/security/codec.py: strict canonical unpadded Base64URL encoding/decoding and deterministic UTF-8 JSON serialization.
- Envelope parsing rejects duplicate JSON keys, unknown fields, non-canonical Base64 fields, incorrect lengths, unsupported versions, and oversized inputs.
- Authentication failures use a single authentication_failed error rather than disclosing which authentication input was wrong.

Install dependencies with python -m pip install -e ".[security]".

Example:

    from supy_ai.security.sesu444 import (
        generate_signing_keypair,
        protect_ed25519_private_key,
        unprotect_ed25519_private_key,
    )

    private_key, public_key = generate_signing_keypair()
    protected = protect_ed25519_private_key(private_key, "use-a-strong-user-passphrase")
    restored = unprotect_ed25519_private_key(protected, "use-a-strong-user-passphrase")
    assert restored == private_key

The protected key wrapper is still a file containing encrypted key material; its password must not be stored beside it. Losing the password means the key cannot be recovered. Applications must not log the plaintext key or password.

## Key hierarchy and platform integration

- Device-protected root material should be held by the operating system keystore when available.
- Per-purpose data-encryption keys should be derived or wrapped under the root key.
- User passwords are not encryption keys directly; Argon2id derives a key-encryption key.
- Android: Android Keystore; prefer hardware-backed keys when supported and report when not.
- Windows: DPAPI / Windows Credential Manager.
- Other platforms: use the platform secure-storage API; do not silently fall back to plaintext.

## Threat boundaries

SESU444 helps protect data at rest and verify signed data. It cannot protect plaintext from a compromised device, malware running with the user's privileges, screenshots, an unlocked session, weak recovery practices, or intentional export. The Python helpers do not themselves integrate Android Keystore, DPAPI, or a hardware security module.

## Security process and release gate

CI runs cryptographic unit tests and dependency vulnerability auditing. Further work is required for known-answer vectors, cross-language compatibility, key rotation/revocation, platform keystore integration, fuzzing, and independent security review. Do not call SESU444 production-ready, certified, unhackable, or stronger than all other encryption until those gates are independently satisfied.
