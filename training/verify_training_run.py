"""Verify HighNode run manifest, cumulative token ledger, and weight hashes."""
import argparse
import json
from pathlib import Path

from training.checkpoint_integrity import verify_weight_files
from training.token_ledger import load_ledger


def verify_training_run(run_dir, target_tokens=1_000_000_000_000):
    root = Path(run_dir).resolve()
    manifest_path = root / "highnode_training_run.json"
    if not manifest_path.is_file():
        raise ValueError("training_run_manifest_missing")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(manifest, dict) or manifest.get("project") != "HighNode":
        raise ValueError("invalid_training_run_manifest")
    weight_report = verify_weight_files(root, manifest.get("checkpoint_weight_files"))
    ledger = load_ledger(root)
    if ledger is None:
        raise ValueError("cumulative_token_ledger_missing")
    recorded = manifest.get("cumulative_training_token_accounting")
    if recorded != ledger["totals"]:
        raise ValueError("manifest_and_ledger_token_totals_mismatch")
    actual = recorded["training_input_tokens_consumed"]
    return {
        "verified": True,
        "run_status": manifest.get("status"),
        "global_step": ledger["global_step"],
        "training_input_tokens_consumed": actual,
        "training_supervised_tokens_consumed": recorded["training_supervised_tokens_consumed"],
        "target_tokens": target_tokens,
        "target_reached": actual >= target_tokens,
        "weight_files": weight_report,
        "warning": "Integrity verification is not a capability evaluation or independent attestation of hardware and data provenance.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True)
    parser.add_argument("--target-tokens", type=int, default=1_000_000_000_000)
    args = parser.parse_args()
    try:
        result = verify_training_run(args.run_dir, args.target_tokens)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
