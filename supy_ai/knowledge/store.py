"""SUSU666: local SQLite catalog and full-text retrieval."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from hashlib import sha256
from pathlib import Path
import re
import sqlite3
from typing import Iterable


@dataclass(frozen=True)
class SearchHit:
    address: str
    source_id: str
    title: str
    section: str
    text: str
    score: float


def _clean(value: str) -> str:
    return re.sub(r"\s+", " ", value).strip()


def _chunks(text: str, size: int, overlap: int) -> Iterable[tuple[int, int, str]]:
    if size < 100 or overlap < 0 or overlap >= size:
        raise ValueError("invalid_chunk_configuration")
    start = 0
    length = len(text)
    while start < length:
        end = min(length, start + size)
        if end < length:
            boundary = text.rfind("\n", start + size // 2, end)
            if boundary > start:
                end = boundary
        piece = text[start:end].strip()
        if piece:
            left_trim = len(text[start:end]) - len(text[start:end].lstrip())
            right_trim = len(text[start:end]) - len(text[start:end].rstrip())
            yield start + left_trim, end - right_trim, piece
        if end >= length:
            break
        start = max(start + 1, end - overlap)


class KnowledgeStore:
    """Persistent local index. The SQLite file remains entirely on the caller's device."""

    def __init__(self, database: str | Path = "supy_knowledge.sqlite3") -> None:
        self.database = str(database)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.database)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    def _initialize(self) -> None:
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    source_id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    source_name TEXT NOT NULL,
                    checksum TEXT NOT NULL,
                    language TEXT NOT NULL DEFAULT 'und',
                    revision INTEGER NOT NULL DEFAULT 1,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS chunks (
                    id INTEGER PRIMARY KEY,
                    source_id TEXT NOT NULL REFERENCES documents(source_id) ON DELETE CASCADE,
                    section TEXT NOT NULL,
                    start_offset INTEGER NOT NULL,
                    end_offset INTEGER NOT NULL,
                    address TEXT NOT NULL UNIQUE,
                    text TEXT NOT NULL
                )
            """)
            db.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS chunk_search
                USING fts5(text, title, section, source_id UNINDEXED, content='chunks', content_rowid='id')
            """)
            db.execute("""
                CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
                    INSERT INTO chunk_search(rowid, text, title, section, source_id)
                    SELECT new.id, new.text, d.title, new.section, new.source_id
                    FROM documents d WHERE d.source_id = new.source_id;
                END
            """)
            db.execute("""
                CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
                    INSERT INTO chunk_search(chunk_search, rowid, text, title, section, source_id)
                    VALUES ('delete', old.id, old.text,
                        COALESCE((SELECT title FROM documents WHERE source_id = old.source_id), ''),
                        old.section, old.source_id);
                END
            """)
            db.execute("""
                CREATE TRIGGER IF NOT EXISTS chunks_au AFTER UPDATE ON chunks BEGIN
                    INSERT INTO chunk_search(chunk_search, rowid, text, title, section, source_id)
                    VALUES ('delete', old.id, old.text,
                        COALESCE((SELECT title FROM documents WHERE source_id = old.source_id), ''),
                        old.section, old.source_id);
                    INSERT INTO chunk_search(rowid, text, title, section, source_id)
                    SELECT new.id, new.text, d.title, new.section, new.source_id
                    FROM documents d WHERE d.source_id = new.source_id;
                END
            """)

    def index_text(
        self,
        text: str,
        *,
        title: str,
        source_name: str,
        source_id: str | None = None,
        language: str = "und",
        chunk_size: int = 900,
        overlap: int = 120,
    ) -> dict[str, object]:
        """Index extracted text and return stable source metadata."""
        if not isinstance(text, str) or not text.strip():
            raise ValueError("document_text_is_empty")
        if not title.strip() or not source_name.strip():
            raise ValueError("title_and_source_name_are_required")

        checksum = sha256(text.encode("utf-8")).hexdigest()
        identity = source_id or sha256(source_name.encode("utf-8")).hexdigest()[:24]
        parts = list(_chunks(text, chunk_size, overlap))

        with self._connect() as db:
            db.execute("BEGIN")
            db.execute("DELETE FROM documents WHERE source_id = ?", (identity,))
            db.execute(
                """INSERT INTO documents(source_id,title,source_name,checksum,language)
                   VALUES(?,?,?,?,?)""",
                (identity, title.strip(), source_name.strip(), checksum, language),
            )
            for index, (start, end, piece) in enumerate(parts, start=1):
                address = f"SUSU666:DOC:{identity}:SEC:{index:06d}:CHAR:{start}-{end}:TEXT:V1"
                db.execute(
                    """INSERT INTO chunks(source_id,section,start_offset,end_offset,address,text)
                       VALUES(?,?,?,?,?,?)""",
                    (identity, f"section-{index}", start, end, address, piece),
                )

        return {
            "source_id": identity,
            "title": title.strip(),
            "checksum": checksum,
            "chunks": len(parts),
            "address_prefix": f"SUSU666:DOC:{identity}",
        }

    def search(self, query: str, *, limit: int = 8) -> list[SearchHit]:
        """Search indexed text with FTS5 BM25; query tokens are safely quoted."""
        if not isinstance(query, str) or not query.strip():
            return []
        if not 1 <= limit <= 50:
            raise ValueError("limit_must_be_between_1_and_50")

        terms = re.findall(r"[\w]+", query, flags=re.UNICODE)
        if not terms:
            return []
        expression = " OR ".join('"' + term.replace('"', '""') + '"' for term in terms)

        with self._connect() as db:
            rows = db.execute(
                """SELECT c.address, c.source_id, d.title, c.section, c.text,
                          bm25(chunk_search) AS score
                   FROM chunk_search
                   JOIN chunks c ON c.id = chunk_search.rowid
                   JOIN documents d ON d.source_id = c.source_id
                   WHERE chunk_search MATCH ?
                   ORDER BY score
                   LIMIT ?""",
                (expression, limit),
            ).fetchall()

        return [
            SearchHit(
                address=row["address"],
                source_id=row["source_id"],
                title=row["title"],
                section=row["section"],
                text=row["text"],
                score=float(row["score"]),
            )
            for row in rows
        ]

    def remove(self, source_id: str) -> bool:
        with self._connect() as db:
            cursor = db.execute("DELETE FROM documents WHERE source_id = ?", (source_id,))
            return cursor.rowcount > 0

    def list_documents(self) -> list[dict[str, object]]:
        with self._connect() as db:
            rows = db.execute(
                """SELECT source_id,title,source_name,checksum,language,revision,created_at
                   FROM documents ORDER BY created_at DESC"""
            ).fetchall()
        return [dict(row) for row in rows]
