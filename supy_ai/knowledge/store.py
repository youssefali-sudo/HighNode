"""SUSU666: local SQLite catalog and full-text retrieval."""
from __future__ import annotations

from dataclasses import dataclass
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


def _chunks(text: str, size: int, overlap: int) -> Iterable[tuple[int, int, str]]:
    """Split text near semantic boundaries while preserving exact source offsets.

    Prefer paragraph and line boundaries, then sentence endings (including
    Arabic punctuation), then whitespace. Fall back to a hard character window
    only when no reasonable boundary exists.
    """
    if size < 100 or overlap < 0 or overlap >= size:
        raise ValueError("invalid_chunk_configuration")
    if not isinstance(text, str):
        raise TypeError("document_text_must_be_text")

    start = 0
    length = len(text)
    sentence_endings = ".!?؟。؛;"

    while start < length:
        hard_end = min(length, start + size)
        end = hard_end
        if hard_end < length:
            floor = start + max(1, size // 2)
            # Prefer a paragraph break, then a line break.
            paragraph = text.rfind("\\n\\n", floor, hard_end)
            line = text.rfind("\\n", floor, hard_end)
            if paragraph >= floor:
                end = paragraph + 2
            elif line >= floor:
                end = line + 1
            else:
                # Choose the final sentence terminator followed by whitespace.
                sentence_positions = [
                    pos + 1 for pos in range(floor, hard_end)
                    if text[pos] in sentence_endings
                    and (pos + 1 == length or text[pos + 1].isspace())
                ]
                if sentence_positions:
                    end = sentence_positions[-1]
                else:
                    whitespace = text.rfind(" ", floor, hard_end)
                    if whitespace >= floor:
                        end = whitespace

        raw = text[start:end]
        piece = raw.strip()
        if piece:
            left_trim = len(raw) - len(raw.lstrip())
            right_trim = len(raw) - len(raw.rstrip())
            yield start + left_trim, end - right_trim, piece

        if end >= length:
            break
        # Keep overlap but always make forward progress.
        next_start = max(start + 1, end - overlap)
        # Avoid starting in the middle of a UTF-16-like surrogate pair is
        # unnecessary in Python; code-point offsets are the canonical offsets.
        start = next_start


class KnowledgeStore:
    """Persistent local index. The SQLite file stays on the caller's device."""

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
                    title TEXT NOT NULL,
                    section TEXT NOT NULL,
                    start_offset INTEGER NOT NULL,
                    end_offset INTEGER NOT NULL,
                    address TEXT NOT NULL UNIQUE,
                    text TEXT NOT NULL
                )
            """)
            db.execute("""
                CREATE VIRTUAL TABLE IF NOT EXISTS chunk_search
                USING fts5(text, title, section, source_id UNINDEXED,
                           content='chunks', content_rowid='id')
            """)
            db.execute("""
                CREATE TRIGGER IF NOT EXISTS chunks_ai AFTER INSERT ON chunks BEGIN
                    INSERT INTO chunk_search(rowid, text, title, section, source_id)
                    VALUES (new.id, new.text, new.title, new.section, new.source_id);
                END
            """)
            db.execute("""
                CREATE TRIGGER IF NOT EXISTS chunks_ad AFTER DELETE ON chunks BEGIN
                    INSERT INTO chunk_search(chunk_search, rowid, text, title, section, source_id)
                    VALUES ('delete', old.id, old.text, old.title, old.section, old.source_id);
                END
            """)
            db.execute("""
                CREATE TRIGGER IF NOT EXISTS chunks_au AFTER UPDATE ON chunks BEGIN
                    INSERT INTO chunk_search(chunk_search, rowid, text, title, section, source_id)
                    VALUES ('delete', old.id, old.text, old.title, old.section, old.source_id);
                    INSERT INTO chunk_search(rowid, text, title, section, source_id)
                    VALUES (new.id, new.text, new.title, new.section, new.source_id);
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
        """Index extracted text and return its SUSU666 source identity."""
        if not isinstance(text, str) or not text.strip():
            raise ValueError("document_text_is_empty")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("title_is_required")
        if not isinstance(source_name, str) or not source_name.strip():
            raise ValueError("source_name_is_required")

        checksum = sha256(text.encode("utf-8")).hexdigest()
        identity = source_id or sha256(source_name.encode("utf-8")).hexdigest()[:24]
        parts = list(_chunks(text, chunk_size, overlap))

        with self._connect() as db:
            db.execute("BEGIN")
            previous = db.execute(
                "SELECT revision, checksum, title, source_name, language FROM documents WHERE source_id = ?", (identity,)
            ).fetchone()
            if previous and (
                previous["checksum"] == checksum
                and previous["title"] == title.strip()
                and previous["source_name"] == source_name.strip()
                and previous["language"] == language
            ):
                count = db.execute(
                    "SELECT COUNT(*) FROM chunks WHERE source_id = ?", (identity,)
                ).fetchone()[0]
                return {
                    "source_id": identity,
                    "title": title.strip(),
                    "checksum": checksum,
                    "chunks": int(count),
                    "revision": int(previous["revision"]),
                    "unchanged": True,
                    "address_prefix": f"SUSU666:DOC:{identity}",
                }
            revision = (int(previous["revision"]) + 1) if previous else 1
            db.execute("DELETE FROM documents WHERE source_id = ?", (identity,))
            db.execute(
                """INSERT INTO documents(source_id,title,source_name,checksum,language,revision)
                   VALUES(?,?,?,?,?,?)""",
                (identity, title.strip(), source_name.strip(), checksum, language, revision),
            )
            for index, (start, end, piece) in enumerate(parts, start=1):
                address = f"SUSU666:DOC:{identity}:SEC:{index:06d}:CHAR:{start}-{end}:TEXT:V{revision}"
                db.execute(
                    """INSERT INTO chunks(source_id,title,section,start_offset,end_offset,address,text)
                       VALUES(?,?,?,?,?,?,?)""",
                    (identity, title.strip(), f"section-{index}", start, end, address, piece),
                )

        return {
            "source_id": identity,
            "title": title.strip(),
            "checksum": checksum,
            "chunks": len(parts),
            "revision": revision,
            "unchanged": False,
            "address_prefix": f"SUSU666:DOC:{identity}",
        }

    def index_file(
        self,
        path: str | Path,
        *,
        title: str | None = None,
        source_id: str | None = None,
        language: str = "und",
    ) -> dict[str, object]:
        """Read a supported local file and add it to the knowledge index."""
        from .readers import read_document

        source = Path(path)
        extracted = read_document(source)
        return self.index_text(
            extracted,
            title=title or source.stem,
            source_name=source.name,
            source_id=source_id,
            language=language,
        )

    def search(self, query: str, *, limit: int = 8, source_prefix: str | None = None) -> list[SearchHit]:
        """Search with FTS5 BM25; user terms are quoted before query parsing."""
        if not isinstance(query, str) or not query.strip():
            return []
        if not 1 <= limit <= 50:
            raise ValueError("limit_must_be_between_1_and_50")

        terms = re.findall(r"[\w]+", query, flags=re.UNICODE)
        if not terms:
            return []
        expression = " OR ".join('"' + term.replace('"', '""') + '"' for term in terms)

        with self._connect() as db:
            sql = """SELECT c.address, c.source_id, d.title, c.section, c.text,
                            bm25(chunk_search) AS score
                     FROM chunk_search
                     JOIN chunks c ON c.id = chunk_search.rowid
                     JOIN documents d ON d.source_id = c.source_id
                     WHERE chunk_search MATCH ?"""
            params: list[object] = [expression]
            if source_prefix is not None:
                sql += " AND substr(c.source_id, 1, ?) = ?"
                params.extend([len(source_prefix), source_prefix])
            sql += " ORDER BY score LIMIT ?"
            params.append(limit)
            rows = db.execute(sql, params).fetchall()

        return [
            SearchHit(row["address"], row["source_id"], row["title"],
                      row["section"], row["text"], float(row["score"]))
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
