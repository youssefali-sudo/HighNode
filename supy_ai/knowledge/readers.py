"""Small, dependency-light document readers for SUSU666.

Readers extract text only. They never execute embedded content or fetch remote
resources. PDF support is optional and uses pypdf when installed.
"""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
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

    if suffix in {".txt", ".md", ".markdown", ".rst", ".csv", ".json", ".yaml", ".yml", ".py", ".js", ".ts", ".java", ".cpp", ".c", ".h", ".rs"}:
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

    if suffix == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError as exc:
            raise RuntimeError("PDF support requires the optional 'pypdf' package") from exc
        reader = PdfReader(str(source))
        return "\n".join(page.extract_text() or "" for page in reader.pages)

    raise ValueError(f"unsupported_document_type:{suffix or 'no_extension'}")
