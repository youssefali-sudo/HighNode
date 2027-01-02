"""Audit Unicode writing-system coverage in UTF-8 corpus files."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import unicodedata


def script_of(char: str) -> str:
    category = unicodedata.category(char)
    if category.startswith("M"):
        return "Inherited"
    if category.startswith(("P", "N", "S", "Z")):
        return "Common"
    name = unicodedata.name(char, "")
    prefixes = (
        ("ARABIC", "Arabic"), ("HEBREW", "Hebrew"), ("LATIN", "Latin"),
        ("CYRILLIC", "Cyrillic"), ("GREEK", "Greek"),
        ("DEVANAGARI", "Devanagari"), ("BENGALI", "Bengali"),
        ("GURMUKHI", "Gurmukhi"), ("GUJARATI", "Gujarati"),
        ("TAMIL", "Tamil"), ("TELUGU", "Telugu"), ("KANNADA", "Kannada"),
        ("MALAYALAM", "Malayalam"), ("THAI", "Thai"), ("LAO", "Lao"),
        ("MYANMAR", "Myanmar"), ("KHMER", "Khmer"), ("HIRAGANA", "Hiragana"),
        ("KATAKANA", "Katakana"), ("CJK", "Han"), ("IDEOGRAPH", "Han"),
        ("HANGUL", "Hangul"), ("ETHIOPIC", "Ethiopic"),
        ("ARMENIAN", "Armenian"), ("GEORGIAN", "Georgian"),
        ("SINHALA", "Sinhala"), ("TIBETAN", "Tibetan"),
        ("CHEROKEE", "Cherokee"), ("CANADIAN SYLLABICS", "Canadian_Aboriginal"),
        ("OGHAM", "Ogham"), ("RUNIC", "Runic"),
    )
    for prefix, label in prefixes:
        if name.startswith(prefix):
            return label
    if not name:
        return "Unassigned"
    return "Other"


def audit_files(paths):
    scripts = Counter()
    codepoints = Counter()
    total = 0
    replacements = 0
    controls = 0
    files = []
    for raw_path in paths:
        path = Path(raw_path)
        data = path.read_text(encoding="utf-8")
        local_count = Counter()
        for char in data:
            total += 1
            local_count[script_of(char)] += 1
            codepoints[f"U+{ord(char):04X}"] += 1
            if char == "\ufffd":
                replacements += 1
            if unicodedata.category(char) == "Cc" and char not in "\n\r\t":
                controls += 1
        scripts.update(local_count)
        files.append({
            "path": str(path),
            "characters": len(data),
            "scripts": dict(sorted(local_count.items())),
        })
    return {
        "format": "highnode_unicode_coverage_v1",
        "total_codepoints": total,
        "script_counts": dict(sorted(scripts.items())),
        "replacement_characters": replacements,
        "unexpected_control_characters": controls,
        "top_codepoints": [
            {"codepoint": codepoint, "count": count}
            for codepoint, count in codepoints.most_common(100)
        ],
        "files": files,
        "warning": "Unicode script counts are not language counts or proof of model fluency.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", action="append", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    if any(not Path(path).is_file() for path in args.input):
        parser.error("Every input must be an existing UTF-8 text file")
    try:
        report = audit_files(args.input)
    except (OSError, UnicodeError) as exc:
        parser.error(str(exc))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(output),
        "total_codepoints": report["total_codepoints"],
        "script_counts": report["script_counts"],
        "replacement_characters": report["replacement_characters"],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
