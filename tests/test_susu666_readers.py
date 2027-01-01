import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from supy_ai.knowledge.readers import read_document


class ReaderTests(unittest.TestCase):
    def test_reads_docx_paragraphs(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.docx"
            document = """<?xml version="1.0" encoding="UTF-8"?>
            <w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
              <w:body><w:p><w:r><w:t>SUPY knowledge</w:t></w:r></w:p></w:body>
            </w:document>"""
            with ZipFile(path, "w") as archive:
                archive.writestr("word/document.xml", document)
            self.assertEqual(read_document(path).strip(), "SUPY knowledge")


if __name__ == "__main__":
    unittest.main()
