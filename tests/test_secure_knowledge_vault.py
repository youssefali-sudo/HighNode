import sqlite3
import tempfile
import unittest
from pathlib import Path

from supy_ai.knowledge.secure_vault import EncryptedKnowledgeVault


class EncryptedKnowledgeVaultTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.database = Path(self.temp.name) / "secure.sqlite3"

    def tearDown(self):
        self.temp.cleanup()

    def test_round_trip_and_search(self):
        vault = EncryptedKnowledgeVault(self.database, "a-long-vault-password")
        vault.put(
            "doc-001",
            title="مقدمة في الذكاء الاصطناعي",
            text="HighNode uses encrypted local knowledge storage.",
            language="ar",
        )
        document = vault.get("doc-001")
        self.assertEqual(document["title"], "مقدمة في الذكاء الاصطناعي")
        self.assertEqual(document["language"], "ar")
        hits = vault.search("encrypted knowledge")
        self.assertEqual([hit["source_id"] for hit in hits], ["doc-001"])

    def test_database_does_not_contain_plaintext_content(self):
        secret_title = "TOP SECRET KNOWLEDGE TITLE"
        secret_body = "plaintext document content must not appear in database"
        vault = EncryptedKnowledgeVault(self.database, "a-long-vault-password")
        vault.put("opaque-id", title=secret_title, text=secret_body)
        with sqlite3.connect(self.database) as db:
            payload = db.execute(
                "SELECT payload FROM encrypted_documents WHERE source_id = ?",
                ("opaque-id",),
            ).fetchone()[0]
        self.assertNotIn(secret_title.encode(), payload)
        self.assertNotIn(secret_body.encode(), payload)

    def test_wrong_password_fails_authentication(self):
        EncryptedKnowledgeVault(self.database, "correct-password").put(
            "doc-1", title="Private", text="Do not expose"
        )
        wrong = EncryptedKnowledgeVault(self.database, "wrong-password")
        with self.assertRaisesRegex(ValueError, "authentication_failed"):
            wrong.get("doc-1")

    def test_record_id_is_authenticated_as_associated_data(self):
        vault = EncryptedKnowledgeVault(self.database, "correct-password")
        vault.put("doc-a", title="Title", text="Body")
        with sqlite3.connect(self.database) as db:
            payload = db.execute(
                "SELECT payload FROM encrypted_documents WHERE source_id = ?",
                ("doc-a",),
            ).fetchone()[0]
            db.execute(
                "UPDATE encrypted_documents SET source_id = ? WHERE source_id = ?",
                ("doc-b", "doc-a"),
            )
        moved = vault.get("doc-b")
        self.assertIsNone(moved)
        # The original encrypted payload cannot be opened under another record identity.
        from supy_ai.security.sesu444 import decrypt_bytes
        with self.assertRaisesRegex(ValueError, "authentication_failed"):
            decrypt_bytes(
                bytes(payload),
                "correct-password",
                associated_data=b"HighNode:SUSU666:document:doc-b:v1",
            )

    def test_remove_and_list_sources(self):
        vault = EncryptedKnowledgeVault(self.database, "a-long-vault-password")
        vault.put("doc-a", title="A", text="alpha")
        self.assertEqual(vault.list_sources(), ["doc-a"])
        self.assertTrue(vault.remove("doc-a"))
        self.assertFalse(vault.remove("doc-a"))
        self.assertEqual(vault.list_sources(), [])


if __name__ == "__main__":
    unittest.main()
