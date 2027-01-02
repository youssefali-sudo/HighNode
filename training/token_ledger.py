"""Checkpoint-persisted cumulative training token accounting."""
import json
import os
from pathlib import Path

FORMAT = "highnode_token_ledger_v1"
FIELDS = (
    "training_input_tokens_consumed",
    "training_supervised_tokens_consumed",
    "training_microbatches",
)


def empty_totals():
    return {field: 0 for field in FIELDS}


def validate_ledger(value):
    if not isinstance(value, dict) or value.get("format") != FORMAT:
        raise ValueError("invalid_training_token_ledger_format")
    totals = value.get("totals")
    if not isinstance(totals, dict):
        raise ValueError("invalid_training_token_ledger_totals")
    normalized = {}
    for field in FIELDS:
        number = totals.get(field)
        if isinstance(number, bool) or not isinstance(number, int) or number < 0:
            raise ValueError("invalid_training_token_ledger_field:" + field)
        normalized[field] = number
    step = value.get("global_step")
    if isinstance(step, bool) or not isinstance(step, int) or step < 0:
        raise ValueError("invalid_training_token_ledger_global_step")
    return {"format": FORMAT, "global_step": step, "totals": normalized}


def load_ledger(checkpoint_dir):
    path = Path(checkpoint_dir) / "highnode_token_ledger.json"
    if not path.is_file():
        return None
    return validate_ledger(json.loads(path.read_text(encoding="utf-8")))


def combine_totals(previous, current):
    previous = previous or empty_totals()
    if set(current) != set(FIELDS) or set(previous) != set(FIELDS):
        raise ValueError("invalid_training_token_totals_fields")
    result = {}
    for field in FIELDS:
        a, b = previous[field], current[field]
        if any(isinstance(x, bool) or not isinstance(x, int) or x < 0 for x in (a, b)):
            raise ValueError("invalid_training_token_total:" + field)
        result[field] = a + b
    return result


def write_ledger(checkpoint_dir, global_step, totals):
    directory = Path(checkpoint_dir)
    directory.mkdir(parents=True, exist_ok=True)
    payload = validate_ledger({
        "format": FORMAT,
        "global_step": global_step,
        "totals": totals,
    })
    destination = directory / "highnode_token_ledger.json"
    temporary = destination.with_suffix(".json.tmp")
    temporary.write_text(
        json.dumps(payload, sort_keys=True, indent=2) + "\n",
        encoding="utf-8",
    )
    os.replace(temporary, destination)
    return str(destination)
