import json
import unittest

from supy_ai.security.sesu444 import (
    decrypt_bytes,
    encrypt_bytes,
    generate_signing_keypair,
    sign_manifest,
    verify_manifest,
)


class Sesu444Tests(unittest.TestCase):
    def test_authenticated_encryption_round_trip(self):
        plaintext = b"private SUPY knowledge"
        encrypted = encrypt_bytes(plaintext, "a-long-test-passphrase", associated_data=b"record-1")
        self.assertNotIn(plaintext, encrypted)
        self.assertEqual(
            decrypt_bytes(encrypted, "a-long-test-passphrase", associated_data=b"record-1"),
            plaintext,
        )

    def test_wrong_password_and_aad_are_rejected(self):
        encrypted = encrypt_bytes(b"secret", "correct-password")
        with self.assertRaisesRegex(ValueError, "authentication_failed"):
            decrypt_bytes(encrypted, "wrong-password")
        with self.assertRaisesRegex(ValueError, "authentication_failed"):
            decrypt_bytes(encrypted, "correct-password", associated_data=b"other-record")

    def test_tampered_ciphertext_is_rejected(self):
        encrypted = encrypt_bytes(b"integrity matters", "correct-password")
        envelope = json.loads(encrypted)
        envelope["ciphertext"] = envelope["ciphertext"][:-2] + "AA"
        with self.assertRaises(ValueError):
            decrypt_bytes(json.dumps(envelope).encode(), "correct-password")

    def test_ed25519_manifest_signature(self):
        private_key, public_key = generate_signing_keypair()
        manifest = b'{"version":"1.0.0","artifact":"supy"}'
        signature = sign_manifest(private_key, manifest)
        self.assertTrue(verify_manifest(public_key, manifest, signature))
        self.assertFalse(verify_manifest(public_key, manifest + b"tampered", signature))


if __name__ == "__main__":
    unittest.main()
