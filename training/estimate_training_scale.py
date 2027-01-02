"""Estimate trillion-token training time from measured throughput.

This is arithmetic only. It never launches training or treats corpus size as
processed tokens. Supply throughput measured on the intended model and hardware.
"""
import argparse
import json
import math

TARGET_TOKENS = 1_000_000_000_000


def estimate_training_scale(tokens_per_second, target_tokens=TARGET_TOKENS,
                            measured_seconds=None, measured_tokens=None):
    if isinstance(tokens_per_second, bool) or not isinstance(tokens_per_second, (int, float)) or not math.isfinite(tokens_per_second) or tokens_per_second <= 0:
        raise ValueError("tokens_per_second_must_be_positive_finite")
    if isinstance(target_tokens, bool) or not isinstance(target_tokens, int) or target_tokens <= 0:
        raise ValueError("target_tokens_must_be_positive_integer")
    if (measured_seconds is None) != (measured_tokens is None):
        raise ValueError("measured_seconds_and_tokens_must_be_supplied_together")
    if measured_seconds is not None:
        if isinstance(measured_seconds, bool) or not isinstance(measured_seconds, (int, float)) or not math.isfinite(measured_seconds) or measured_seconds <= 0:
            raise ValueError("measured_seconds_must_be_positive_finite")
        if isinstance(measured_tokens, bool) or not isinstance(measured_tokens, int) or measured_tokens <= 0:
            raise ValueError("measured_tokens_must_be_positive_integer")
        observed = measured_tokens / measured_seconds
        if not math.isclose(observed, tokens_per_second, rel_tol=0.05):
            raise ValueError("throughput_does_not_match_measured_sample")
    seconds = target_tokens / tokens_per_second
    return {
        "format": "highnode_training_scale_estimate_v1",
        "target_tokens": target_tokens,
        "measured_tokens_per_second": tokens_per_second,
        "estimated_seconds": seconds,
        "estimated_days": seconds / 86400,
        "estimated_365_day_years": seconds / (365 * 86400),
        "measured_sample": (
            {"tokens": measured_tokens, "seconds": measured_seconds}
            if measured_seconds is not None else None
        ),
        "warning": (
            "Estimate only: assumes sustained measured throughput. It excludes "
            "evaluation, checkpointing, data stalls, restarts, hardware failures, "
            "and does not prove that any tokens have been trained."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tokens-per-second", type=float, required=True,
                        help="Measured end-to-end training throughput, not theoretical peak")
    parser.add_argument("--target-tokens", type=int, default=TARGET_TOKENS)
    parser.add_argument("--measured-seconds", type=float)
    parser.add_argument("--measured-tokens", type=int)
    parser.add_argument("--output")
    args = parser.parse_args()
    try:
        result = estimate_training_scale(
            args.tokens_per_second, args.target_tokens,
            args.measured_seconds, args.measured_tokens,
        )
    except ValueError as exc:
        parser.error(str(exc))
    rendered = json.dumps(result, indent=2)
    if args.output:
        from pathlib import Path
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)


if __name__ == "__main__":
    main()
