# SESU444 — Local Security Architecture

**Status: initial Python cryptographic helpers implemented; platform key storage and independent review remain pending. Not a certified cryptographic product.**

SESU444 is HighNode's security integration layer. It must use established, reviewed cryptographic implementations. It must not invent a new cipher or claim to be stronger than all existing encryption.

## Cryptographic building blocks

- Authenticated encryption: AES-256-GCM or XChaCha20-Poly1305 from a maintained library.
- Password-based key derivation: Argon2id with parameters benchmarked for the device and stored with the encrypted record.
- Public-key signatures: Ed25519 for signed manifests and update verification where appropriate.
- Transport encryption for optional network features: TLS 1.3.
- Randomness: operating-system cryptographically secure random number generator.

Use a vetted library and its documented nonce/key rules. Never reuse an AEAD nonce with the same key.

## Implemented Python helpers

The initial module is `supy_ai/security/sesu444.py`:
- AES-256-GCM authenticated encryption with a fresh OS-generated nonce per encryption.
- Argon2id password-based key derivation with versioned, fixed parameters recorded in the envelope.
- Associated data support to bind ciphertext to a record or context.
- Ed25519 manifest signing and verification helpers.

Install the optional dependencies with `python -m pip install -e ".[security]"`. The envelope is versioned so future migrations can be explicit. Callers remain responsible for password UX, secure key storage, recovery, and lifecycle management.

## Key hierarchy

- Device-protected root material is held by the operating system keystore when available.
- Per-purpose data-encryption keys are derived or wrapped under the root key.
- User passwords are not encryption keys directly; Argon2id derives a key-encryption key.
- Recovery keys, if offered, are generated locally and shown once with clear recovery warnings.
- Key rotation and revocation are versioned operations.
- Keys and plaintext secrets must never be committed to the repository, logs, crash reports, or model prompts.

## Platform integration

- Android: Android Keystore; prefer hardware-backed keys when the device supports them, and report when it does not.
- Windows: DPAPI / Windows Credential Manager for protected secrets.
- Other platforms: use the platform's secure storage API; do not silently fall back to plaintext.

## Threat boundaries

SESU444 protects data at rest and in transit and helps enforce local access controls. It cannot protect plaintext from a compromised device, malware running with the user's privileges, screenshots, an unlocked session, weak recovery practices, or a user who intentionally exports data.

## Open-source security process

- Publish threat model, supported algorithms, dependency versions, and reproducible tests.
- Run dependency and static-analysis checks in CI.
- Add known-answer tests, tamper tests, nonce-handling tests, key-rotation tests, and platform storage tests.
- Provide SECURITY.md with a private vulnerability-reporting route.
- Require independent review before claiming production security.
- Do not describe the system as unhackable or "stronger than any encryption."

## Release gate

SESU444 must not be marked production-ready until implementation, tests, platform review, and an independent security assessment are complete.
