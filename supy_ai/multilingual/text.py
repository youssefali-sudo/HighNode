"""Unicode-first multilingual text utilities for HighNode.

This module provides language-neutral text handling and conservative script hints.
It does not claim language identification or model fluency for every language.
"""
from __future__ import annotations

from dataclasses import dataclass
import unicodedata


@dataclass(frozen=True)
class TextProfile:
    normalized_text: str
    scripts: tuple[str, ...]
    has_rtl: bool
    has_ltr: bool


# Unicode script names are intentionally broad; script != language.
_SCRIPT_PREFIXES = {
    "ARABIC": "Arab",
    "HEBREW": "Hebr",
    "LATIN": "Latn",
    "CYRILLIC": "Cyrl",
    "GREEK": "Grek",
    "DEVANAGARI": "Deva",
    "BENGALI": "Beng",
    "GURMUKHI": "Guru",
    "GUJARATI": "Gujr",
    "TAMIL": "Taml",
    "TELUGU": "Telu",
    "KANNADA": "Knda",
    "MALAYALAM": "Mlym",
    "THAI": "Thai",
    "LAO": "Laoo",
    "MYANMAR": "Mymr",
    "KHMER": "Khmr",
    "HIRAGANA": "Hira",
    "KATAKANA": "Kana",
    "CJK": "Hani",
    "IDEOGRAPH": "Hani",
    "HANGUL": "Hang",
    "ETHIOPIC": "Ethi",
    "ARMENIAN": "Armn",
    "GEORGIAN": "Geor",
    "SINHALA": "Sinh",
    "TIBETAN": "Tibt",
    "CHEROKEE": "Cher",
    "CANADIAN SYLLABICS": "Cans",
    "OGHAM": "Ogam",
    "RUNIC": "Runr",
}


def normalize_text(text: str) -> str:
    """Normalize canonically while preserving meaningful characters and spacing."""
    if not isinstance(text, str):
        raise TypeError("text_must_be_string")
    value = unicodedata.normalize("NFC", text)
    # Normalize line endings and tabs, but do not remove joiners/diacritics.
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = "\n".join(" ".join(line.split()) for line in value.split("\n"))
    return value.strip()


def profile_text(text: str) -> TextProfile:
    """Return script and bidi hints; these are not a language-ID prediction."""
    normalized = normalize_text(text)
    scripts: set[str] = set()
    has_rtl = False
    has_ltr = False
    for char in normalized:
        if char.isspace() or unicodedata.category(char).startswith(("P", "N", "S", "M")):
            continue
        bidi = unicodedata.bidirectional(char)
        if bidi in {"R", "AL", "AN"}:
            has_rtl = True
        elif bidi in {"L", "EN"}:
            has_ltr = True
        name = unicodedata.name(char, "")
        for prefix, code in _SCRIPT_PREFIXES.items():
            if name.startswith(prefix):
                scripts.add(code)
                break
    return TextProfile(normalized, tuple(sorted(scripts)), has_rtl, has_ltr)


def validate_language_tag(tag: str) -> str:
    """Validate a practical BCP-47-like tag without restricting the language set."""
    if not isinstance(tag, str):
        raise TypeError("language_tag_must_be_string")
    value = tag.strip().replace("_", "-")
    parts = value.split("-")
    if not parts or not (2 <= len(parts[0]) <= 8) or not parts[0].isalpha():
        raise ValueError("invalid_language_tag")
    if any(not part or len(part) > 8 or not part.isalnum() for part in parts[1:]):
        raise ValueError("invalid_language_tag")
    return "-".join(part.lower() if i == 0 else part for i, part in enumerate(parts))
