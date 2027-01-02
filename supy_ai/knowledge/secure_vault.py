"""Encrypted local knowledge vault for SUSU666.

Unlike the FTS-backed KnowledgeStore, this vault stores only encrypted
document payloads. Search decrypts records in-process and ranks matching
terms in memory; it does not create a plaintext search index.
"""
from __future__ import annotations

import json
import re
import sqlite3
from pathlib import Path
from typing import Any

from supy_ai.security.codec import canonical_json_bytes
from supy_ai.security.sesu444 import decrypt_bytes, encrypt_bytes


class EncryptedKnowledgeVault:
    """Password-protected local document store with encrypted-at-rest payloads."""

    def __init__(self, database: str | Path, password: str) -> None:
        if not isinstance(password, str) or not password:
            raise ValueError("password_is_required")
        self.database = str(database)
        self._password = password
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.database)
        db.execute("PRAGMA foreign_keys = ON")
        return db

    def _initialize(self) -> None:
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS encrypted_documents (
                    source_id TEXT PRIMARY KEY,
                    payload BLOB NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)

    @staticmethod
    def _aad(source_id: str) -> bytes:
        return ("HighNode:SUSU666:document:" + source_id + ":v1").encode("utf-8")

    def put(self, source_id: str, *, title: str, text: str, language: str = "und") -> dict[str, Any]:
        """Encrypt and atomically store a document; metadata stays inside ciphertext."""
        for field, value in (("source_id", source_id), ("title", title), ("text", text), ("language", language)):
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field}_is_required")
        document = {
            "version": 1,
            "source_id": source_id,
            "title": title,
            "text": text,
            "language": language,
        }
        encrypted = encrypt_bytes(
            canonical_json_bytes(document),
            self._password,
            associated_data=self._aad(source_id),
        )
        with self._connect() as db:
            db.execute(
                """INSERT INTO encrypted_documents(source_id,payload) VALUES(?,?)
                   ON CONFLICT(source_id) DO UPDATE SET
                   payload=excluded.payload, created_at=CURRENT_TIMESTAMP""",
                (source_id, encrypted),
            )
        return {"source_id": source_id, "encrypted": True, "bytes_stored": len(encrypted)}

    def get(self, source_id: str) -> dict[str, Any] | None:
        """Fetch and authenticate one document. Wrong passwords fail closed."""
        with self._connect() as db:
            row = db.execute(
                "SELECT payload FROM encrypted_documents WHERE source_id = ?",
                (source_id,),
            ).fetchone()
        if row is None:
            return None
        raw = decrypt_bytes(bytes(row[0]), self._password, associated_data=self._aad(source_id))
        try:
            document = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("invalid_decrypted_document") from exc
        if (
            not isinstance(document, dict)
            or document.get("version") != 1
            or document.get("source_id") != source_id
            or not isinstance(document.get("title"), str)
            or not isinstance(document.get("text"), str)
            or not isinstance(document.get("language"), str)
        ):
            raise ValueError("invalid_decrypted_document")
        return document

    def search(self, query: str, *, limit: int = 8) -> list[dict[str, Any]]:
        """Search decrypted records in memory; no plaintext FTS index is persisted."""
        if not isinstance(query, str) or not query.strip():
            return []
        if not 1 <= limit <= 50:
            raise ValueError("limit_must_be_between_1_and_50")
        terms = list(dict.fromkeys(re.findall(r"[\w]+", query.casefold(), flags=re.UNICODE)))
        if not terms:
            return []
        with self._connect() as db:
            rows = db.execute(
                "SELECT source_id FROM encrypted_documents ORDER BY created_at DESC"
            ).fetchall()
        hits = []
        for (source_id,) in rows:
            document = self.get(source_id)
            if document is None:
                continue
            haystack = (document["title"] + "\n" + document["text"]).casefold()
            score = sum(haystack.count(term) for term in terms)
            if score:
                hits.append({
                    "source_id": source_id,
                    "title": document["title"],
                    "text": document["text"],
                    "language": document["language"],
                    "score": score,
                })
        hits.sort(key=lambda item: (-item["score"], item["source_id"]))
        return hits[:limit]

    def remove(self, source_id: str) -> bool:
        with self._connect() as db:
            cursor = db.execute(
                "DELETE FROM encrypted_documents WHERE source_id = ?",
                (source_id,),
            )
            return cursor.rowcount > 0

    def list_sources(self) -> list[str]:
        """List opaque source identifiers only; titles and content remain encrypted."""
        with self._connect() as db:
            rows = db.execute(
                "SELECT source_id FROM encrypted_documents ORDER BY created_at DESC"
            ).fetchall()
        return [str(row[0]) for row in rows]
