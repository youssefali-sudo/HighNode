"""Measure tokenizer round-trip, unknown IDs and Unicode script coverage.

Script coverage is a tokenizer compatibility diagnostic only. It does not
claim that a model understands, writes or reasons in any listed language.
"""
import argparse
import json
import unicodedata
from collections import defaultdict
from pathlib import Path


SCRIPT_PREFIXES = (
    ("ARABIC", "Arabic"), ("LATIN", "Latin"), ("CYRILLIC", "Cyrillic"),
    ("GREEK", "Greek"), ("HEBREW", "Hebrew"), ("ARMENIAN", "Armenian"),
    ("GEORGIAN", "Georgian"), ("ETHIOPIC", "Ethiopic"),
    ("DEVANAGARI", "Devanagari"), ("BENGALI", "Bengali"),
    ("GURMUKHI", "Gurmukhi"), ("GUJARATI", "Gujarati"),
    ("ORIYA", "Odia"), ("TAMIL", "Tamil"), ("TELUGU", "Telugu"),
    ("KANNADA", "Kannada"), ("MALAYALAM", "Malayalam"),
    ("SINHALA", "Sinhala"), ("THAI", "Thai"), ("LAO", "Lao"),
    ("MYANMAR", "Myanmar"), ("KHMER", "Khmer"),
    ("HIRAGANA", "Hiragana"), ("KATAKANA", "Katakana"),
    ("HANGUL", "Hangul"), ("CJK UNIFIED IDEOGRAPH", "Han"),
    ("CJK COMPATIBILITY IDEOGRAPH", "Han"),
)


def character_script(character):
    """Return a coarse Unicode script label for a letter, else None."""
    if not unicodedata.category(character).startswith("L"):
        return None
    name = unicodedata.name(character, "")
    for prefix, script in SCRIPT_PREFIXES:
        if name.startswith(prefix):
            return script
    return "Other"


def scripts_in(text):
    return {script for char in text if (script := character_script(char))}


def evaluate_tokenizer(tokenizer, texts):
    rows = []
    totals = {
        "characters": 0, "tokens": 0, "unknown_tokens": 0,
        "round_trip_exact": 0, "arabic_samples": 0,
        "latin_samples": 0, "mixed_samples": 0,
    }
    by_script = defaultdict(lambda: {
        "samples": 0, "letters": 0, "tokens_overlapping_script": 0,
        "unknown_tokens_overlapping_script": 0, "round_trip_exact": 0,
    })
    unknown_id = tokenizer.unk_token_id

    for index, text in enumerate(texts, 1):
        if not isinstance(text, str) or not text.strip():
            continue
        encoded = tokenizer(
            text, add_special_tokens=False, return_offsets_mapping=True
        )
        token_ids = encoded["input_ids"]
        offsets = encoded["offset_mapping"]
        if len(token_ids) != len(offsets):
            raise ValueError("tokenizer_offsets_length_mismatch")
        decoded = tokenizer.decode(token_ids, skip_special_tokens=False)
        scripts = scripts_in(text)
        arabic = "Arabic" in scripts
        latin = "Latin" in scripts
        unknown = sum(
            1 for token_id in token_ids
            if unknown_id is not None and token_id == unknown_id
        )
        exact = decoded == text
        totals["characters"] += len(text)
        totals["tokens"] += len(token_ids)
        totals["unknown_tokens"] += unknown
        totals["round_trip_exact"] += int(exact)
        totals["arabic_samples"] += int(arabic)
        totals["latin_samples"] += int(latin)
        totals["mixed_samples"] += int(arabic and latin)

        letters_by_script = {
            script: sum(1 for char in text if character_script(char) == script)
            for script in scripts
        }
        tokens_by_script = defaultdict(int)
        unknown_by_script = defaultdict(int)
        for token_id, (start, end) in zip(token_ids, offsets):
            if not isinstance(start, int) or not isinstance(end, int):
                raise ValueError("tokenizer_offsets_must_be_integer_pairs")
            if start < 0 or end < start or end > len(text):
                raise ValueError("tokenizer_offset_out_of_range")
            if start == end:
                continue
            for script in scripts_in(text[start:end]):
                tokens_by_script[script] += 1
                if unknown_id is not None and token_id == unknown_id:
                    unknown_by_script[script] += 1

        for script in scripts:
            item = by_script[script]
            item["samples"] += 1
            item["letters"] += letters_by_script[script]
            item["tokens_overlapping_script"] += tokens_by_script[script]
            item["unknown_tokens_overlapping_script"] += unknown_by_script[script]
            item["round_trip_exact"] += int(exact)

        rows.append({
            "line": index, "characters": len(text), "tokens": len(token_ids),
            "unknown_tokens": unknown, "round_trip_exact": exact,
            "scripts": sorted(scripts), "contains_arabic": arabic,
            "contains_latin": latin,
        })

    if not rows:
        raise ValueError("no_nonempty_text_samples")
    script_report = {}
    for script, values in sorted(by_script.items()):
        token_count = values["tokens_overlapping_script"]
        letters = values["letters"]
        script_report[script] = {
            **values,
            "round_trip_exact_rate": values["round_trip_exact"] / values["samples"],
            "unknown_token_rate_overlapping_script": (
                values["unknown_tokens_overlapping_script"] / token_count
                if token_count else 0.0
            ),
            "tokens_per_letter": token_count / letters if letters else 0.0,
        }
    return {
        "protocol": "tokenizer_unicode_script_coverage_v3",
        "samples": len(rows), "characters": totals["characters"],
        "tokens": totals["tokens"], "unknown_tokens": totals["unknown_tokens"],
        "unknown_token_rate": (
            totals["unknown_tokens"] / totals["tokens"] if totals["tokens"] else 0.0
        ),
        "round_trip_exact_count": totals["round_trip_exact"],
        "round_trip_exact_rate": totals["round_trip_exact"] / len(rows),
        "tokens_per_character": (
            totals["tokens"] / totals["characters"] if totals["characters"] else 0.0
        ),
        "arabic_samples": totals["arabic_samples"],
        "latin_samples": totals["latin_samples"],
        "mixed_arabic_latin_samples": totals["mixed_samples"],
        "scripts_detected": sorted(by_script), "script_coverage": script_report,
        "per_sample": rows,
        "warning": (
            "Unicode script coverage, fertility and round-trip checks measure "
            "tokenizer compatibility only; they do not measure language "
            "understanding, generation quality, factuality or reasoning. "
            "Tokens spanning multiple scripts are counted in each overlapping script."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tokenizer", required=True, help="Local tokenizer directory")
    parser.add_argument("--input", action="append", required=True, help="UTF-8 text file; repeatable")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    paths = [Path(path) for path in args.input]
    if any(not path.is_file() for path in paths):
        parser.error("Every input must be an existing file")
    try:
        from transformers import AutoTokenizer
        tokenizer = AutoTokenizer.from_pretrained(
            args.tokenizer, local_files_only=True, trust_remote_code=False
        )
        if not getattr(tokenizer, "is_fast", False):
            raise ValueError("fast_tokenizer_required_for_offset_based_script_metrics")
        texts = []
        for path in paths:
            texts.extend(path.read_text(encoding="utf-8").splitlines())
        report = evaluate_tokenizer(tokenizer, texts)
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except (OSError, UnicodeError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
