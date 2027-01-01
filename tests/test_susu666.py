from pathlib import Path

import pytest

from supy_ai.knowledge import KnowledgeStore
from supy_ai.knowledge.readers import read_document


def test_index_search_and_remove(tmp_path: Path):
    store = KnowledgeStore(tmp_path / "knowledge.sqlite3")
    text = (
        "Photosynthesis converts light energy into chemical energy in plants. "
        "Chlorophyll absorbs light, while carbon dioxide and water are used "
        "to produce sugars and oxygen. "
    ) * 12

    metadata = store.index_text(
        text,
        title="Biology basics",
        source_name="biology-notes.txt",
        source_id="biology-01",
        chunk_size=240,
        overlap=40,
    )

    assert metadata["chunks"] > 1
    hits = store.search("chlorophyll produces oxygen")
    assert hits
    assert hits[0].address.startswith("SUSU666:DOC:biology-01:")
    assert hits[0].title == "Biology basics"
    assert store.remove("biology-01") is True
    assert store.search("chlorophyll") == []


def test_rejects_empty_text_and_bad_limits(tmp_path: Path):
    store = KnowledgeStore(tmp_path / "knowledge.sqlite3")
    with pytest.raises(ValueError, match="document_text_is_empty"):
        store.index_text("  ", title="Empty", source_name="empty.txt")
    with pytest.raises(ValueError, match="limit_must_be_between"):
        store.search("test", limit=0)


def test_reads_plain_text_and_html(tmp_path: Path):
    plain = tmp_path / "notes.txt"
    plain.write_text("A local knowledge engine.", encoding="utf-8")
    assert "knowledge engine" in read_document(plain)

    html = tmp_path / "page.html"
    html.write_text("<h1>Title</h1><script>bad()</script><p>Useful text</p>", encoding="utf-8")
    extracted = read_document(html)
    assert "Title" in extracted
    assert "Useful text" in extracted
    assert "bad()" not in extracted


def test_rejects_unknown_file_type(tmp_path: Path):
    unknown = tmp_path / "data.bin"
    unknown.write_bytes(b"binary")
    with pytest.raises(ValueError, match="unsupported_document_type"):
        read_document(unknown)
