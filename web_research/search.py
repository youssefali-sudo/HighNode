"""Bounded web search adapter. Search snippets are untrusted reference material."""
import re
from urllib.parse import urlparse


def _provider_search(query, max_results):
    try:
        from ddgs import DDGS
    except ImportError as exc:
        raise RuntimeError("Install SUPY AI web extras: pip install -e '.[web]'") from exc
    try:
        return DDGS().text(query, max_results=max_results, safesearch="moderate")
    except Exception as exc:
        raise RuntimeError("web_search_provider_failed") from exc


def search_web(query, max_results=5, provider=None):
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query_must_be_nonempty")
    if len(query) > 500:
        raise ValueError("query_too_long")
    if not isinstance(max_results, int) or isinstance(max_results, bool) or not 1 <= max_results <= 8:
        raise ValueError("max_results_out_of_range")
    results = (provider or _provider_search)(query.strip(), max_results)
    cleaned = []
    seen = set()
    for item in results or []:
        if not isinstance(item, dict):
            continue
        url = item.get("href") or item.get("url") or ""
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password:
            continue
        if parsed.hostname in seen:
            continue
        title = re.sub(r"\s+", " ", str(item.get("title") or "Untitled source")).strip()[:240]
        snippet = re.sub(r"\s+", " ", str(item.get("body") or item.get("snippet") or "")).strip()[:1200]
        if not snippet:
            continue
        seen.add(parsed.hostname)
        cleaned.append({"title": title, "url": url[:2000], "snippet": snippet})
        if len(cleaned) >= max_results:
            break
    return cleaned
