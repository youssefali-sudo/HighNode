import json
import unittest

from supy_ai.security.codec import (
    canonical_json_bytes,
    decode_base64url,
    encode_base64url,
)
from supy_ai.security.sesu444 import (
    decrypt_bytes,
    encrypt_bytes,
    generate_signing_keypair,
    protect_ed25519_private_key,
    sign_manifest,
    unprotect_ed25519_private_key,
    verify_manifest,
)


class Sesu444Tests(unittest.TestCase):
    def test_authenticated_encryption_round_trip(self):
        plaintext = b"private HighNode knowledge"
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

    def test_duplicate_json_keys_and_unknown_fields_are_rejected(self):
        encrypted = encrypt_bytes(b"strict parsing", "correct-password")
        duplicate = encrypted.replace(b'"version":1', b'"version":1,"version":1')
        with self.assertRaisesRegex(ValueError, "duplicate_json_key"):
            decrypt_bytes(duplicate, "correct-password")
        envelope = json.loads(encrypted)
        envelope["unexpected"] = True
        with self.assertRaisesRegex(ValueError, "invalid_envelope_fields"):
            decrypt_bytes(json.dumps(envelope).encode(), "correct-password")

    def test_ed25519_private_key_can_be_password_protected(self):
        private_key, public_key = generate_signing_keypair()
        protected = protect_ed25519_private_key(private_key, "a-long-key-password")
        self.assertNotIn(private_key, protected)
        recovered = unprotect_ed25519_private_key(protected, "a-long-key-password")
        self.assertEqual(recovered, private_key)
        signature = sign_manifest(recovered, b"HighNode release manifest")
        self.assertTrue(verify_manifest(public_key, b"HighNode release manifest", signature))
        with self.assertRaisesRegex(ValueError, "authentication_failed"):
            unprotect_ed25519_private_key(protected, "wrong-password")

    def test_invalid_key_material_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "invalid_ed25519_private_key"):
            protect_ed25519_private_key(b"short", "password")


class CodecTests(unittest.TestCase):
    def test_base64url_round_trip_and_canonical_form(self):
        sample = "HighNode عربي 🔐".encode("utf-8")
        encoded = encode_base64url(sample)
        self.assertNotIn("=", encoded)
        self.assertEqual(decode_base64url(encoded), sample)
        with self.assertRaisesRegex(ValueError, "invalid_base64url"):
            decode_base64url("not+url/safe=")

    def test_base64url_rejects_invalid_length_and_oversize(self):
        with self.assertRaisesRegex(ValueError, "invalid_base64url_length"):
            decode_base64url("a")
        with self.assertRaisesRegex(ValueError, "decoded_payload_too_large"):
            decode_base64url(encode_base64url(b"12345"), max_decoded_bytes=4)

    def test_canonical_json_is_stable_utf8_and_rejects_nan(self):
        value = {"z": 1, "arabic": "مرحبا"}
        self.assertEqual(
            canonical_json_bytes(value),
            '{"arabic":"مرحبا","z":1}'.encode("utf-8"),
        )
        with self.assertRaisesRegex(ValueError, "value_is_not_canonical_json"):
            canonical_json_bytes({"bad": float("nan")})


if __name__ == "__main__":
    unittest.main()
