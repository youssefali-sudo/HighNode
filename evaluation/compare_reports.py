"""Paired comparison of two SUPY local-evaluation reports on identical cases."""
import argparse
import json
import math
from collections import defaultdict
from pathlib import Path


def _load(path):
    report = json.loads(Path(path).read_text(encoding="utf-8"))
    cases = report.get("per_case")
    if not isinstance(cases, list) or not cases:
        raise ValueError("report_missing_per_case_results")
    indexed = {}
    for item in cases:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            raise ValueError("invalid_per_case_record")
        if item["id"] in indexed:
            raise ValueError("duplicate_case_id")
        if not isinstance(item.get("accepted_answer"), bool):
            raise ValueError("missing_accepted_answer_boolean")
        if not isinstance(item.get("normalized_exact_match"), bool):
            raise ValueError("missing_normalized_exact_match_boolean")
        category = item.get("category", "uncategorized")
        if not isinstance(category, str):
            raise ValueError("invalid_case_category")
        indexed[item["id"]] = {
            "accepted": item["accepted_answer"],
            "exact": item["normalized_exact_match"],
            "category": category,
        }
    return indexed


def exact_mcnemar_p_value(candidate_wins, baseline_wins):
    """Two-sided exact binomial McNemar p-value for paired binary outcomes."""
    discordant = candidate_wins + baseline_wins
    if discordant == 0:
        return 1.0
    tail = sum(math.comb(discordant, i) for i in range(min(candidate_wins, baseline_wins) + 1))
    return min(1.0, 2.0 * tail / (2 ** discordant))


def _metric_comparison(baseline, candidate, metric):
    wins = losses = ties = 0
    for case_id in baseline:
        left = baseline[case_id][metric]
        right = candidate[case_id][metric]
        if right and not left:
            wins += 1
        elif left and not right:
            losses += 1
        else:
            ties += 1
    total = len(baseline)
    return {
        "baseline_successes": sum(item[metric] for item in baseline.values()),
        "candidate_successes": sum(item[metric] for item in candidate.values()),
        "baseline_rate": sum(item[metric] for item in baseline.values()) / total,
        "candidate_rate": sum(item[metric] for item in candidate.values()) / total,
        "absolute_delta": (sum(item[metric] for item in candidate.values()) - sum(item[metric] for item in baseline.values())) / total,
        "candidate_wins": wins,
        "candidate_losses": losses,
        "ties": ties,
        "exact_mcnemar_p_value": exact_mcnemar_p_value(wins, losses),
    }


def compare_reports(baseline_path, candidate_path):
    baseline = _load(baseline_path)
    candidate = _load(candidate_path)
    if set(baseline) != set(candidate):
        raise ValueError("benchmark_case_ids_do_not_match")
    for case_id in baseline:
        if baseline[case_id]["category"] != candidate[case_id]["category"]:
            raise ValueError("benchmark_categories_do_not_match:" + case_id)

    categories = defaultdict(dict)
    for case_id, item in baseline.items():
        categories[item["category"]][case_id] = None
    by_category = {}
    for category, ids in sorted(categories.items()):
        subset_baseline = {key: baseline[key] for key in ids}
        subset_candidate = {key: candidate[key] for key in ids}
        by_category[category] = {
            "cases": len(ids),
            "accepted_answer": _metric_comparison(subset_baseline, subset_candidate, "accepted"),
            "normalized_exact_match": _metric_comparison(subset_baseline, subset_candidate, "exact"),
        }
    return {
        "protocol": "supy_paired_report_comparison_v1",
        "cases": len(baseline),
        "same_case_set": True,
        "accepted_answer": _metric_comparison(baseline, candidate, "accepted"),
        "normalized_exact_match": _metric_comparison(baseline, candidate, "exact"),
        "by_category": by_category,
        "interpretation_warning": (
            "Exact paired p-values quantify changes on this fixed test set only. "
            "They do not establish broad capability, semantic quality, or superiority to other models. "
            "Review errors and preserve a separate untouched final test set."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", required=True)
    parser.add_argument("--candidate", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        result = compare_reports(args.baseline, args.candidate)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))
    destination = Path(args.output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
