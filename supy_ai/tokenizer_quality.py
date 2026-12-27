"""Measure local tokenizer round-trip, unknown IDs and language coverage."""
import argparse
import json
import re
from pathlib import Path


ARABIC_RE = re.compile(r"[\u0600-\u06FF]")
LATIN_RE = re.compile(r"[A-Za-z]")


def evaluate_tokenizer(tokenizer, texts):
    rows = []
    totals = {
        "characters": 0,
        "tokens": 0,
        "unknown_tokens": 0,
        "round_trip_exact": 0,
        "arabic_samples": 0,
        "latin_samples": 0,
        "mixed_samples": 0,
    }
    unknown_id = tokenizer.unk_token_id

    for index, text in enumerate(texts, 1):
        if not isinstance(text, str) or not text.strip():
            continue
        token_ids = tokenizer.encode(text, add_special_tokens=False)
        decoded = tokenizer.decode(token_ids, skip_special_tokens=False)
        arabic = bool(ARABIC_RE.search(text))
        latin = bool(LATIN_RE.search(text))
        unknown = sum(1 for token_id in token_ids if unknown_id is not None and token_id == unknown_id)
        exact = decoded == text
        totals["characters"] += len(text)
        totals["tokens"] += len(token_ids)
        totals["unknown_tokens"] += unknown
        totals["round_trip_exact"] += int(exact)
        totals["arabic_samples"] += int(arabic)
        totals["latin_samples"] += int(latin)
        totals["mixed_samples"] += int(arabic and latin)
        rows.append({
            "line": index,
            "characters": len(text),
            "tokens": len(token_ids),
            "unknown_tokens": unknown,
            "round_trip_exact": exact,
            "contains_arabic": arabic,
            "contains_latin": latin,
        })

    if not rows:
        raise ValueError("no_nonempty_text_samples")
    return {
        "protocol": "tokenizer_roundtrip_coverage_v1",
        "samples": len(rows),
        "characters": totals["characters"],
        "tokens": totals["tokens"],
        "unknown_tokens": totals["unknown_tokens"],
        "unknown_token_rate": totals["unknown_tokens"] / totals["tokens"] if totals["tokens"] else 0.0,
        "round_trip_exact_count": totals["round_trip_exact"],
        "round_trip_exact_rate": totals["round_trip_exact"] / len(rows),
        "tokens_per_character": totals["tokens"] / totals["characters"] if totals["characters"] else 0.0,
        "arabic_samples": totals["arabic_samples"],
        "latin_samples": totals["latin_samples"],
        "mixed_arabic_latin_samples": totals["mixed_samples"],
        "per_sample": rows,
        "warning": "Coverage and round-trip checks do not measure language understanding or tokenizer quality by themselves.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tokenizer", required=True, help="Local tokenizer directory")
    parser.add_argument("--input", action="append", required=True, help="UTF-8 text file; repeatable")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    paths = [Path(path) for path in args.input]
    if any(not path.is_file() for path in paths):
        parser.error("Every input must be an existing local file")
    try:
        from transformers import AutoTokenizer
        tokenizer = AutoTokenizer.from_pretrained(
            args.tokenizer, local_files_only=True, trust_remote_code=False
        )
        texts = []
        for path in paths:
            texts.extend(path.read_text(encoding="utf-8").splitlines())
        report = evaluate_tokenizer(tokenizer, texts)
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
