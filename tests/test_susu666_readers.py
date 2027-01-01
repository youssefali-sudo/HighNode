import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from openpyxl import Workbook

from supy_ai.knowledge.readers import read_document


class ReaderTests(unittest.TestCase):
    def test_reads_epub_spine_order(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.epub"
            container = """<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
              <rootfiles><rootfile full-path="OEBPS/content.opf"/></rootfiles></container>"""
            package = """<package xmlns="http://www.idpf.org/2007/opf">
              <manifest><item id="chapter" href="chapter.xhtml" media-type="application/xhtml+xml"/></manifest>
              <spine><itemref idref="chapter"/></spine></package>"""
            with ZipFile(path, "w") as archive:
                archive.writestr("META-INF/container.xml", container)
                archive.writestr("OEBPS/content.opf", package)
                archive.writestr("OEBPS/chapter.xhtml", "<h1>Physics</h1><p>Motion and energy</p>")
            text = read_document(path)
            self.assertIn("Physics", text)
            self.assertIn("Motion and energy", text)

    def test_reads_xlsx_sheets(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.xlsx"
            workbook = Workbook()
            sheet = workbook.active
            sheet.title = "Chemistry"
            sheet.append(["Element", "Symbol"])
            sheet.append(["Oxygen", "O"])
            workbook.save(path)
            workbook.close()
            text = read_document(path)
            self.assertIn("Chemistry", text)
            self.assertIn("Oxygen", text)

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
