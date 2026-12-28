"""Run transparent exact-match evaluation against a local SUPY checkpoint."""
import json
import re
import time
import unicodedata
from collections import Counter
from pathlib import Path


def normalize_answer(value):
    """Normalize harmless Unicode/Arabic variants for exact-match scoring."""
    value = unicodedata.normalize("NFKC", value).casefold()
    digits = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
    value = value.translate(digits).replace("ـ", "")
    value = "".join(
        char for char in value
        if unicodedata.category(char) != "Mn"
    )
    return re.sub(r"\s+", " ", value).strip()


def load_cases(path):
    cases = []
    with Path(path).open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            if not line.strip():
                raise ValueError(f"line_{line_number}:blank_line")
            try:
                row = json.loads(line)
            except json.JSONDecodeError as exc:
                raise ValueError(f"line_{line_number}:invalid_json") from exc
            if not isinstance(row, dict) or not {"prompt", "reference"}.issubset(row):
                raise ValueError(f"line_{line_number}:missing_prompt_or_reference")
            if set(row) - {"id", "category", "prompt", "reference"}:
                raise ValueError(f"line_{line_number}:unknown_fields")
            for key in ("prompt", "reference"):
                if not isinstance(row[key], str) or not row[key].strip():
                    raise ValueError(f"line_{line_number}:invalid_{key}")
            for key in ("id", "category"):
                if key in row and (not isinstance(row[key], str) or not row[key].strip()):
                    raise ValueError(f"line_{line_number}:invalid_{key}")
            cases.append(row)
    if not cases:
        raise ValueError("evaluation_set_is_empty")
    return cases


def evaluate(runtime, cases, generation_kwargs=None):
    generation_kwargs = generation_kwargs or {}
    results = []
    category_counts = Counter()
    category_matches = Counter()
    total_seconds = 0.0
    output_words = 0

    for index, case in enumerate(cases, 1):
        started = time.perf_counter()
        if hasattr(runtime, "generate_messages"):
            prediction = runtime.generate_messages(
                [{"role": "user", "content": case["prompt"]}],
                **generation_kwargs,
            )
        else:
            prediction = runtime.generate(case["prompt"], **generation_kwargs)
        elapsed = time.perf_counter() - started
        if not isinstance(prediction, str):
            raise TypeError("runtime_output_must_be_text")
        matched = normalize_answer(prediction) == normalize_answer(case["reference"])
        category = case.get("category", "uncategorized")
        category_counts[category] += 1
        category_matches[category] += int(matched)
        total_seconds += elapsed
        output_words += len(prediction.split())
        results.append({
            "id": case.get("id", str(index)),
            "category": category,
            "exact_match": matched,
            "latency_seconds": round(elapsed, 6),
        })

    exact_matches = sum(item["exact_match"] for item in results)
    return {
        "protocol": "normalized_exact_match_v1",
        "metric_warning": "Exact match is a narrow metric; it does not measure reasoning quality or semantic equivalence.",
        "cases": len(results),
        "exact_matches": exact_matches,
        "exact_match_rate": exact_matches / len(results),
        "total_generation_seconds": round(total_seconds, 6),
        "average_latency_seconds": round(total_seconds / len(results), 6),
        "output_words_per_second": round(output_words / total_seconds, 3) if total_seconds else None,
        "by_category": {
            key: {
                "cases": category_counts[key],
                "exact_matches": category_matches[key],
                "exact_match_rate": category_matches[key] / category_counts[key],
            }
            for key in sorted(category_counts)
        },
        "per_case": results,
        "privacy_note": "Prompts and generated answers are intentionally omitted from this report.",
    }


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--input", required=True, help="JSONL with prompt/reference and optional id/category")
    parser.add_argument("--output", required=True)
    parser.add_argument("--max-new-tokens", type=int, default=128)
    args = parser.parse_args()
    if not 1 <= args.max_new_tokens <= 2048:
        parser.error("--max-new-tokens must be between 1 and 2048")
    try:
        from inference.runtime import LocalModelRuntime
        cases = load_cases(args.input)
        runtime = LocalModelRuntime(args.checkpoint)
        runtime.load()
        report = evaluate(runtime, cases, {"max_new_tokens": args.max_new_tokens, "temperature": 0})
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    except (OSError, ValueError, RuntimeError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
