import tempfile
import unittest
from pathlib import Path

from supy_ai.knowledge import KnowledgeStore
from supy_ai.knowledge.readers import read_document


class Susu666Tests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.store = KnowledgeStore(Path(self.temp_dir.name) / "knowledge.sqlite3")

    def test_index_search_and_remove(self):
        text = (
            "Photosynthesis converts light energy into chemical energy in plants. "
            "Chlorophyll absorbs light, while carbon dioxide and water are used "
            "to produce sugars and oxygen. "
        ) * 12
        metadata = self.store.index_text(
            text, title="Biology basics", source_name="biology-notes.txt",
            source_id="biology-01", chunk_size=240, overlap=40,
        )
        self.assertGreater(metadata["chunks"], 1)
        hits = self.store.search("chlorophyll produces oxygen")
        self.assertTrue(hits)
        self.assertTrue(hits[0].address.startswith("SUSU666:DOC:biology-01:"))
        self.assertEqual(hits[0].title, "Biology basics")
        self.assertTrue(self.store.remove("biology-01"))
        self.assertEqual(self.store.search("chlorophyll"), [])

    def test_index_file_and_reindex(self):
        source = Path(self.temp_dir.name) / "science.md"
        source.write_text("# Astronomy\\nStars emit light through nuclear fusion.", encoding="utf-8")
        first = self.store.index_file(source, language="en")
        second = self.store.index_file(source, title="Astronomy notes", language="en")
        self.assertEqual(first["source_id"], second["source_id"])
        self.assertEqual(first["revision"], 1)
        self.assertEqual(second["revision"], 2)
        third = self.store.index_file(source, title="Astronomy notes", language="en")
        self.assertEqual(third["revision"], 2)
        self.assertTrue(third["unchanged"])
        self.assertEqual(self.store.list_documents()[0]["title"], "Astronomy notes")
        self.assertTrue(self.store.search("nuclear fusion"))

    def test_arabic_chunking_preserves_source_offsets(self):
        from supy_ai.knowledge.store import _chunks

        source = ("هذه فقرة عن الذكاء الاصطناعي. " * 8) + "\\n\\n" + ("وهذه فقرة ثانية عن الاسترجاع؟ " * 8)
        chunks = list(_chunks(source, 180, 30))
        self.assertGreater(len(chunks), 1)
        for start, end, piece in chunks:
            self.assertEqual(source[start:end], piece)
            self.assertGreater(end, start)
        self.assertTrue(any("؟" in piece or "." in piece for _, _, piece in chunks))

    def test_chunk_configuration_rejects_invalid_overlap(self):
        from supy_ai.knowledge.store import _chunks

        with self.assertRaisesRegex(ValueError, "invalid_chunk_configuration"):
            list(_chunks("x" * 500, 100, 100))

    def test_validation(self):
        with self.assertRaisesRegex(ValueError, "document_text_is_empty"):
            self.store.index_text("  ", title="Empty", source_name="empty.txt")
        with self.assertRaisesRegex(ValueError, "limit_must_be_between"):
            self.store.search("test", limit=0)

    def test_plain_text_and_html_readers(self):
        plain = Path(self.temp_dir.name) / "notes.txt"
        plain.write_text("A local knowledge engine.", encoding="utf-8")
        self.assertIn("knowledge engine", read_document(plain))
        html = Path(self.temp_dir.name) / "page.html"
        html.write_text("<h1>Title</h1><script>bad()</script><p>Useful text</p>", encoding="utf-8")
        extracted = read_document(html)
        self.assertIn("Title", extracted)
        self.assertIn("Useful text", extracted)
        self.assertNotIn("bad()", extracted)

    def test_unknown_file_type(self):
        unknown = Path(self.temp_dir.name) / "data.bin"
        unknown.write_bytes(b"binary")
        with self.assertRaisesRegex(ValueError, "unsupported_document_type"):
            read_document(unknown)


if __name__ == "__main__":
    unittest.main()
