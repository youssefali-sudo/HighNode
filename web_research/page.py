"""Bounded HTTPS page extraction for search-result enrichment."""
import ipaddress
import socket
from html.parser import HTMLParser
from urllib.parse import urlparse

MAX_BYTES = 1_000_000
BLOCKED_TAGS = {"script", "style", "noscript", "svg", "iframe", "form", "nav", "footer", "header"}


def validate_public_https_url(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("only_public_https_urls_allowed")
    host = parsed.hostname.rstrip(".")
    if host.lower() in {"localhost", "localhost.localdomain"}:
        raise ValueError("non_public_host")
    try:
        addresses = [ipaddress.ip_address(host)]
    except ValueError:
        try:
            records = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
        except OSError as exc:
            raise ValueError("host_resolution_failed") from exc
        addresses = []
        for record in records:
            try:
                addresses.append(ipaddress.ip_address(record[4][0]))
            except ValueError:
                continue
    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("non_public_host")
    return parsed


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.title_parts = []
        self.in_title = False
        self.skip_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag == "title" and self.skip_depth == 0:
            self.in_title = True
        if tag in BLOCKED_TAGS:
            self.skip_depth += 1
        elif tag in {"p", "br", "div", "li", "h1", "h2", "h3", "article", "section"} and self.skip_depth == 0:
            self.parts.append(" ")

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False
        if tag in BLOCKED_TAGS and self.skip_depth:
            self.skip_depth -= 1
        elif tag in {"p", "div", "li", "h1", "h2", "h3", "article", "section"} and self.skip_depth == 0:
            self.parts.append(" ")

    def handle_data(self, data):
        if self.skip_depth:
            return
        clean = " ".join(data.split())
        if not clean:
            return
        if self.in_title:
            self.title_parts.append(clean)
        else:
            self.parts.append(clean)

    def result(self):
        import re
        title = re.sub(r"\s+", " ", " ".join(self.title_parts)).strip()[:240]
        text = re.sub(r"\s+", " ", " ".join(self.parts)).strip()
        return title, text[:6000]


def fetch_page(url, client_factory=None):
    try:
        import httpx
    except ImportError as exc:
        raise RuntimeError("Install HighNode web extras: pip install -e .[web]") from exc
    if client_factory is None:
        client_factory = httpx.Client
    timeout = httpx.Timeout(6.0, connect=3.0)
    parsed = validate_public_https_url(url)
    headers = {"User-Agent": "HighNode-AI-Research/0.1", "Accept": "text/html,application/xhtml+xml"}
    try:
        with client_factory(timeout=timeout, follow_redirects=False, trust_env=False, headers=headers) as client:
            with client.stream("GET", url) as response:
                if response.status_code != 200:
                    return None
                media_type = response.headers.get("content-type", "").split(";")[0].strip().lower()
                if media_type not in {"text/html", "application/xhtml+xml"}:
                    return None
                chunks = []
                total = 0
                for chunk in response.iter_bytes():
                    total += len(chunk)
                    if total > MAX_BYTES:
                        return None
                    chunks.append(chunk)
                html = b"".join(chunks).decode(response.encoding or "utf-8", errors="replace")
    except (httpx.HTTPError, OSError, UnicodeError):
        return None
    parser = TextExtractor()
    parser.feed(html)
    title, text = parser.result()
    if not text:
        return None
    return {"page_title": title or parsed.hostname, "page_text": text}
