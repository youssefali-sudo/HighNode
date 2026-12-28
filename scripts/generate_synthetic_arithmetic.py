"""Generate deterministic, rule-verified bilingual arithmetic data for SUPY experiments.

All examples are generated from integer arithmetic in this script. No external
corpus, pretrained model, or network data is used.
"""
import argparse
import hashlib
import json
import random
from collections import Counter
from pathlib import Path


def make_groups():
    groups = []
    for a in range(20):
        for b in range(20):
            groups.append(("add", a, b, a + b))
            if a >= b:
                groups.append(("subtract", a, b, a - b))
    for a in range(10):
        for b in range(10):
            groups.append(("multiply", a, b, a * b))
    return groups


def split_for(operation, a, b, seed):
    key = f"{seed}:{operation}:{a}:{b}".encode()
    bucket = int(hashlib.sha256(key).hexdigest()[:8], 16) % 10
    return "train" if bucket < 8 else ("validation" if bucket == 8 else "test")


def examples(seed=42):
    result = {"train": [], "validation": [], "test": []}
    for operation, a, b, answer in make_groups():
        split = split_for(operation, a, b, seed)
        if operation == "add":
            ar = f"احسب ناتج {a} + {b}."
            en = f"Calculate {a} plus {b}."
        elif operation == "subtract":
            ar = f"احسب ناتج {a} - {b}."
            en = f"Calculate {a} minus {b}."
        else:
            ar = f"احسب ناتج {a} × {b}."
            en = f"Calculate {a} times {b}."
        for language, prompt in (("ar", ar), ("en", en)):
            row = {
                "messages": [
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": str(answer)},
                ],
                "source": "SUPY deterministic arithmetic generator v1",
                "license": "CC0-1.0",
                "language": language,
                "split": split,
            }
            result[split].append(row)
    rng = random.Random(seed)
    for rows in result.values():
        rng.shuffle(rows)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    destination = Path(args.output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    splits = examples(args.seed)
    counts = {}
    for split, rows in splits.items():
        path = destination / f"{split}.jsonl"
        path.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
            encoding="utf-8",
        )
        counts[split] = len(rows)
    corpus_rows = splits["train"]
    corpus = []
    for row in corpus_rows:
        for message in row["messages"]:
            corpus.append(message["content"])
    (destination / "tokenizer-corpus.txt").write_text("\n".join(corpus) + "\n", encoding="utf-8")
    eval_rows = []
    for index, row in enumerate(splits["test"], 1):
        eval_rows.append({
            "id": f"arithmetic-{index:04d}",
            "category": row["language"] + "_" + ("addition" if ("+" in row["messages"][0]["content"] or "plus" in row["messages"][0]["content"]) else ("subtraction" if ("-" in row["messages"][0]["content"] or "minus" in row["messages"][0]["content"]) else "multiplication")),
            "prompt": row["messages"][0]["content"],
            "reference": row["messages"][1]["content"],
        })
    (destination / "evaluation.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in eval_rows),
        encoding="utf-8",
    )
    groups = make_groups()
    report = {
        "generator": "supy_arithmetic_v1",
        "seed": args.seed,
        "source": "deterministic integer arithmetic rules implemented in this repository",
        "license": "CC0-1.0",
        "group_count": len(groups),
        "records_by_split": counts,
        "evaluation_cases": len(eval_rows),
        "languages": ["ar", "en"],
        "operations": ["addition", "nonnegative_subtraction", "multiplication"],
        "records_per_language": {language: sum(1 for rows in splits.values() for row in rows if row["language"] == language) for language in ("ar", "en")},
        "warning": "Synthetic narrow-domain data only; it cannot teach general language, broad knowledge, or advanced reasoning.",
    }
    (destination / "generation_manifest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
