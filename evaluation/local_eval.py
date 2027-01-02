"""Run transparent evaluation against a local SUPY checkpoint."""
import json
import re
import time
import unicodedata
from collections import Counter
from pathlib import Path


def normalize_answer(value):
    """Normalize harmless Unicode/Arabic variants before comparison."""
    value = unicodedata.normalize("NFKC", value).casefold()
    digits = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
    value = value.translate(digits).replace("ـ", "")
    value = "".join(
        char for char in value
        if unicodedata.category(char) != "Mn"
    )
    # Ignore common punctuation differences, but retain letters and numbers.
    value = "".join(
        char if char.isalnum() or char.isspace() else " "
        for char in value
    )
    return re.sub(r"\s+", " ", value).strip()


def token_f1(prediction, reference):
    """Lexical-overlap diagnostic; NOT a semantic correctness judgment."""
    predicted = normalize_answer(prediction).split()
    expected = normalize_answer(reference).split()
    if not predicted or not expected:
        return float(predicted == expected)
    common = Counter(predicted) & Counter(expected)
    overlap = sum(common.values())
    if not overlap:
        return 0.0
    precision = overlap / len(predicted)
    recall = overlap / len(expected)
    return 2 * precision * recall / (precision + recall)


def wilson_interval(successes, total, z=1.96):
    """95% Wilson score interval for a binomial proportion."""
    if total <= 0:
        raise ValueError("interval_requires_positive_total")
    proportion = successes / total
    denominator = 1 + z * z / total
    center = (proportion + z * z / (2 * total)) / denominator
    margin = (
        z
        * ((proportion * (1 - proportion) / total + z * z / (4 * total * total)) ** 0.5)
        / denominator
    )
    return [round(max(0.0, center - margin), 6), round(min(1.0, center + margin), 6)]


def language_from_category(category):
    """Read the generator's ar_ / en_ category prefix; leave others unknown."""
    if category.startswith("ar_"):
        return "ar"
    if category.startswith("en_"):
        return "en"
    return "unknown"


def _numeric_answer(value):
    """Extract a scalar numeric answer only when the whole/final line is numeric."""
    if not isinstance(value, str):
        return None
    raw = unicodedata.normalize("NFKC", value).casefold()
    digits = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
    raw = raw.translate(digits).replace("ـ", "")
    lines = [line.strip() for line in raw.splitlines() if line.strip()]
    if not lines:
        return None
    candidate = lines[-1]
    candidate = re.sub(r"^(?:answer|result|output|الناتج|الإجابة)\\s*[:：=]?\\s*", "", candidate)
    candidate = candidate.strip().strip(".,،؛; ")
    candidate = candidate.replace(",", "")
    return candidate if re.fullmatch(r"[+-]?\\d+(?:\\.\\d+)?", candidate) else None


def _boolean_answer(value):
    """Map a single unambiguous boolean label to a canonical value."""
    normalized = normalize_answer(value)
    aliases = {
        "true": True, "yes": True, "صح": True, "صحيح": True, "صواب": True,
        "false": False, "no": False, "خطأ": False, "خاطئ": False,
    }
    tokens = normalized.split()
    if not tokens:
        return None
    # Permit a short explanatory prefix, but only trust the final recognized label.
    return aliases.get(tokens[-1])


def accepted_answer(prediction, case):
    """Use explicit alternatives plus narrow, task-aware scalar equivalence."""
    candidates = [case["reference"], *case.get("acceptable_answers", [])]
    normalized_prediction = normalize_answer(prediction)
    if any(normalized_prediction == normalize_answer(item) for item in candidates):
        return True

    category = case.get("category", "").lower()
    if category.endswith(("arithmetic", "python_output")):
        predicted_number = _numeric_answer(prediction)
        if predicted_number is not None:
            return any(
                predicted_number == number
                for number in (_numeric_answer(item) for item in candidates)
                if number is not None
            )
    if category.endswith("boolean_logic"):
        predicted_boolean = _boolean_answer(prediction)
        if predicted_boolean is not None:
            return any(
                predicted_boolean is not None and predicted_boolean == _boolean_answer(item)
                for item in candidates
            )
    return False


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
            required = {"prompt", "reference"}
            allowed = {"id", "category", "prompt", "reference", "acceptable_answers"}
            if not isinstance(row, dict) or not required.issubset(row):
                raise ValueError(f"line_{line_number}:missing_prompt_or_reference")
            if set(row) - allowed:
                raise ValueError(f"line_{line_number}:unknown_fields")
            for key in ("prompt", "reference"):
                if not isinstance(row[key], str) or not row[key].strip():
                    raise ValueError(f"line_{line_number}:invalid_{key}")
            for key in ("id", "category"):
                if key in row and (not isinstance(row[key], str) or not row[key].strip()):
                    raise ValueError(f"line_{line_number}:invalid_{key}")
            if "acceptable_answers" in row:
                answers = row["acceptable_answers"]
                if (not isinstance(answers, list)
                        or any(not isinstance(item, str) or not item.strip() for item in answers)):
                    raise ValueError(f"line_{line_number}:invalid_acceptable_answers")
            cases.append(row)
    if not cases:
        raise ValueError("evaluation_set_is_empty")
    return cases


def evaluate(runtime, cases, generation_kwargs=None):
    generation_kwargs = generation_kwargs or {}
    results = []
    category_counts = Counter()
    category_accepted = Counter()
    category_exact = Counter()
    language_counts = Counter()
    language_accepted = Counter()
    language_exact = Counter()
    total_seconds = 0.0
    output_words = 0
    f1_total = 0.0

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

        accepted = accepted_answer(prediction, case)
        f1 = token_f1(prediction, case["reference"])
        category = case.get("category", "uncategorized")
        category_counts[category] += 1
        category_accepted[category] += int(accepted)
        category_exact[category] += int(normalize_answer(prediction) == normalize_answer(case["reference"]))
        language = language_from_category(category)
        language_counts[language] += 1
        language_accepted[language] += int(accepted)
        language_exact[language] += int(normalize_answer(prediction) == normalize_answer(case["reference"]))
        total_seconds += elapsed
        output_words += len(prediction.split())
        f1_total += f1
        results.append({
            "id": case.get("id", str(index)),
            "category": category,
            "accepted_answer": accepted,
            "normalized_exact_match": normalize_answer(prediction) == normalize_answer(case["reference"]),
            "reference_token_f1": round(f1, 6),
            "latency_seconds": round(elapsed, 6),
        })

    accepted_total = sum(item["accepted_answer"] for item in results)
    return {
        "protocol": "task_aware_answer_acceptance_and_token_f1_v3",
        "metric_warning": (
            "Accepted-answer accuracy checks the reference plus explicitly curated alternatives. "
            "Token F1 measures lexical overlap only; neither metric can reliably judge unrestricted semantic equivalence."
        ),
        "cases": len(results),
        "accepted_answers": accepted_total,
        "accepted_answer_rate": accepted_total / len(results),
        "normalized_exact_matches": sum(item["normalized_exact_match"] for item in results),
        # Backward-compatible names: these count normalized, not byte-for-byte, matches.
        "exact_matches": sum(item["normalized_exact_match"] for item in results),
        "normalized_exact_match_rate": sum(item["normalized_exact_match"] for item in results) / len(results),
        "exact_match_rate": sum(item["normalized_exact_match"] for item in results) / len(results),
        "mean_reference_token_f1": round(f1_total / len(results), 6),
        "total_generation_seconds": round(total_seconds, 6),
        "average_latency_seconds": round(total_seconds / len(results), 6),
        "output_words_per_second": round(output_words / total_seconds, 3) if total_seconds else None,
        "by_category": {
            key: {
                "cases": category_counts[key],
                "accepted_answers": category_accepted[key],
                "accepted_answer_rate": category_accepted[key] / category_counts[key],
                "exact_match_rate": category_exact[key] / category_counts[key],
                "accepted_answer_wilson_95_ci": wilson_interval(category_accepted[key], category_counts[key]),
            }
            for key in sorted(category_counts)
        },
        "by_language": {
            key: {
                "cases": language_counts[key],
                "accepted_answers": language_accepted[key],
                "accepted_answer_rate": language_accepted[key] / language_counts[key],
                "exact_match_rate": language_exact[key] / language_counts[key],
                "accepted_answer_wilson_95_ci": wilson_interval(language_accepted[key], language_counts[key]),
            }
            for key in sorted(language_counts)
        },
        "accepted_answer_wilson_95_ci": wilson_interval(accepted_total, len(results)),
        "per_case": results,
        "privacy_note": "Prompts and generated answers are intentionally omitted from this report.",
    }


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--input", required=True, help="JSONL with prompt/reference and optional acceptable_answers/category/id")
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
