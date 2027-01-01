"""Preflight HighNode training inputs before allocating accelerator time."""
import argparse
import hashlib
import json
from pathlib import Path

from supy_ai.data.validate import validate_file
from supy_ai.model_config import count_model_parameters


def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def inspect_jsonl(path, expected_split):
    count, failures = validate_file(path)
    if failures:
        raise ValueError("invalid_dataset:" + str(failures[:5]))
    if count == 0:
        raise ValueError("empty_dataset:" + str(path))
    observed = set()
    with Path(path).open(encoding="utf-8") as stream:
        for line_number, line in enumerate(stream, 1):
            row = json.loads(line)
            split = row.get("split")
            if split is not None and split != expected_split:
                raise ValueError("wrong_split:" + str(path) + ":" + str(line_number))
            identity = json.dumps(
                {"language": row.get("language", ""), "messages": row["messages"]},
                ensure_ascii=False, sort_keys=True, separators=(",", ":"),
            )
            observed.add(hashlib.sha256(identity.encode("utf-8")).hexdigest())
    return {"records": count, "sha256": file_sha256(path), "content_ids": observed}


def build_readiness_report(config_path, train_path, validation_path, target_min, target_max):
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    model = count_model_parameters(config)
    train = inspect_jsonl(train_path, "train")
    validation = inspect_jsonl(validation_path, "validation") if validation_path else None
    overlap = sorted(train["content_ids"] & validation["content_ids"]) if validation else []
    if overlap:
        raise ValueError("train_validation_content_leakage:" + str(len(overlap)))
    parameters = model["parameters"]
    return {
        "protocol": "highnode_training_preflight_v1",
        "ready": True,
        "model_parameters_estimate": parameters,
        "model_parameters_billions": model["billions"],
        "target_range_parameters": [target_min, target_max],
        "within_target_range": target_min <= parameters <= target_max,
        "train": {key: value for key, value in train.items() if key != "content_ids"},
        "validation": ({key: value for key, value in validation.items() if key != "content_ids"} if validation else None),
        "train_validation_overlap": 0,
        "warning": "A passing preflight proves input consistency only; it does not prove dataset quality, license validity, model quality or training success.",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-config", required=True)
    parser.add_argument("--train-file", required=True)
    parser.add_argument("--validation-file")
    parser.add_argument("--min-parameters", type=int, default=1)
    parser.add_argument("--max-parameters", type=int, default=3_000_000_000)
    parser.add_argument("--output")
    args = parser.parse_args()
    if args.min_parameters <= 0 or args.max_parameters < args.min_parameters:
        parser.error("Invalid parameter range")
    try:
        report = build_readiness_report(
            args.model_config, args.train_file, args.validation_file,
            args.min_parameters, args.max_parameters,
        )
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        destination = Path(args.output)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0 if report["within_target_range"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
