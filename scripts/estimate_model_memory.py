"""Print a planning-only estimate for model memory requirements."""
import argparse
import json
from pathlib import Path

from supy_ai.resource_estimator import estimate_memory


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--sequence-length", type=int, default=2048)
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--dtype", choices=("fp32", "fp16", "bf16"), default="bf16")
    parser.add_argument("--training", action="store_true")
    parser.add_argument("--memory-budget-gib", type=float)
    args = parser.parse_args()
    try:
        config = json.loads(Path(args.config).read_text(encoding="utf-8"))
        result = estimate_memory(
            config, args.sequence_length, args.batch_size, args.dtype, args.training
        )
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))
    if args.memory_budget_gib is not None:
        if args.memory_budget_gib <= 0:
            parser.error("--memory-budget-gib must be positive")
        result["memory_budget_gib"] = args.memory_budget_gib
        result["fits_estimated_budget"] = result["recommended_memory_gib"] <= args.memory_budget_gib
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("fits_estimated_budget", True) else 1


if __name__ == "__main__":
    raise SystemExit(main())
