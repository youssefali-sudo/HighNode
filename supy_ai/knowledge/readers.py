"""Small, dependency-light document readers for SUSU666.

Readers extract text only. They never execute embedded content or fetch remote
resources. PDF support is optional and uses pypdf when installed.
"""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from posixpath import normpath
from urllib.parse import unquote
from zipfile import ZipFile
import xml.etree.ElementTree as ET


class _TextHTMLParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self._skip_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() in {"script", "style", "noscript"}:
            self._skip_depth += 1
        elif tag.lower() in {"p", "div", "br", "li", "h1", "h2", "h3", "tr"}:
            self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() in {"script", "style", "noscript"} and self._skip_depth:
            self._skip_depth -= 1
        elif tag.lower() in {"p", "div", "li", "h1", "h2", "h3", "tr"}:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if not self._skip_depth and data.strip():
            self.parts.append(data.strip())


def read_document(path: str | Path) -> str:
    """Extract UTF-8 text from supported local files; fail clearly otherwise."""
    source = Path(path)
    suffix = source.suffix.lower()

    if suffix in {".txt", ".md", ".markdown", ".rst", ".csv", ".json", ".yaml", ".yml", ".toml", ".xml", ".py", ".pyi", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".java", ".kt", ".kts", ".cpp", ".cc", ".c", ".h", ".hpp", ".rs", ".go", ".cs", ".php", ".rb", ".swift", ".sql", ".css", ".scss", ".sh", ".bash"}:
        return source.read_text(encoding="utf-8-sig")

    if suffix in {".html", ".htm"}:
        parser = _TextHTMLParser()
        parser.feed(source.read_text(encoding="utf-8-sig"))
        return "\n".join(parser.parts)

    if suffix == ".docx":
        with ZipFile(source) as archive:
            xml = archive.read("word/document.xml")
        root = ET.fromstring(xml)
        ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
        paragraphs = []
        for paragraph in root.findall(".//w:p", ns):
            text = "".join(node.text or "" for node in paragraph.findall(".//w:t", ns))
            if text.strip():
                paragraphs.append(text)
        return "\n".join(paragraphs)

    if suffix == ".epub":
        with ZipFile(source) as archive:
            container = ET.fromstring(archive.read("META-INF/container.xml"))
            rootfile = container.find(".//{urn:oasis:names:tc:opendocument:xmlns:container}rootfile")
            if rootfile is None or not rootfile.attrib.get("full-path"):
                raise ValueError("epub_package_not_found")
            package_path = rootfile.attrib["full-path"]
            package_parts = PurePosixPath(package_path)
            if package_parts.is_absolute() or ".." in package_parts.parts:
                raise ValueError("unsafe_epub_package_path")
            package = ET.fromstring(archive.read(package_path))
            ns = {"opf": "http://www.idpf.org/2007/opf"}
            manifest = {
                item.attrib["id"]: item.attrib["href"]
                for item in package.findall(".//opf:manifest/opf:item", ns)
                if item.attrib.get("id") and item.attrib.get("href")
            }
            base = package_parts.parent
            passages = []
            for itemref in package.findall(".//opf:spine/opf:itemref", ns):
                href = manifest.get(itemref.attrib.get("idref", ""))
                if not href:
                    continue
                relative = PurePosixPath(unquote(href))
                joined = PurePosixPath(normpath(str(base / relative)))
                if joined.is_absolute() or ".." in joined.parts:
                    raise ValueError("unsafe_epub_content_path")
                try:
                    markup = archive.read(str(joined)).decode("utf-8-sig", errors="replace")
                except KeyError:
                    continue
                parser = _TextHTMLParser()
                parser.feed(markup)
                passages.append("\n".join(parser.parts))
            return "\n".join(passages)

    if suffix == ".xlsx":
        try:
            from openpyxl import load_workbook
        except ImportError as exc:
            raise RuntimeError("XLSX support requires the optional 'openpyxl' package") from exc
        workbook = load_workbook(source, read_only=True, data_only=True)
        try:
            passages = []
            for sheet in workbook.worksheets:
                passages.append("# " + sheet.title)
                for row in sheet.iter_rows(values_only=True):
                    cells = [str(value) for value in row if value is not None]
                    if cells:
                        passages.append(" | ".join(cells))
            return "\n".join(passages)
        finally:
            workbook.close()

    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("PDF support requires the optional 'pypdf' package") from exc
        reader = PdfReader(str(source))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    raise ValueError(f"unsupported_document_type:{suffix or 'no_extension'}")
