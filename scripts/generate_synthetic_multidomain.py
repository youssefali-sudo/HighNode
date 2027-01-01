"""Generate deterministic, bilingual multi-domain HighNode research data.

Tasks are exact, rule-generated arithmetic, Boolean logic, string transforms,
and small Python expression-output questions. This is synthetic task data,
not natural-language pretraining or a general assistant corpus.
"""
import argparse
import hashlib
import json
import random
from pathlib import Path


def split_for(key, seed):
    digest = hashlib.sha256(f"{seed}:{key}".encode()).hexdigest()
    bucket = int(digest[:8], 16) % 10
    return "train" if bucket < 8 else ("validation" if bucket == 8 else "test")


def task_groups():
    groups = []
    for a in range(20):
        for b in range(20):
            groups.append((f"arith-add-{a}-{b}", "arithmetic", f"Calculate {a} + {b}.", f"احسب {a} + {b}.", str(a + b)))
            if a >= b:
                groups.append((f"arith-sub-{a}-{b}", "arithmetic", f"Calculate {a} - {b}.", f"احسب {a} - {b}.", str(a - b)))
    for a in range(10):
        for b in range(10):
            groups.append((f"arith-mul-{a}-{b}", "arithmetic", f"Calculate {a} * {b}.", f"احسب {a} × {b}.", str(a * b)))

    # Expanded exact arithmetic coverage.
    for a in range(1, 41):
        for b in range(1, 21):
            if a % b == 0:
                groups.append((f"arith-div-{a}-{b}", "arithmetic", f"Calculate {a} / {b} as an integer.", f"احسب {a} / {b} كعدد صحيح.", str(a // b)))
            groups.append((f"arith-mod-{a}-{b}", "arithmetic", f"What is the remainder when {a} is divided by {b}?", f"ما باقي قسمة {a} على {b}؟", str(a % b)))
            if a <= 20:
                groups.append((f"arith-compare-{a}-{b}", "arithmetic", f"Is {a} greater than {b}? Answer True or False.", f"هل {a} أكبر من {b}؟ أجب True أو False.", str(a > b)))
    for a in range(10):
        for b in range(5):
            groups.append((f"arith-power-{a}-{b}", "arithmetic", f"Calculate {a} to the power of {b}.", f"احسب {a} أس {b}.", str(a ** b)))

    for a in (False, True):
        for b in (False, True):
            for op, symbol, fn in (
                ("and", "and", lambda x, y: x and y),
                ("or", "or", lambda x, y: x or y),
                ("xor", "xor", lambda x, y: x != y),
                ("equal", "==", lambda x, y: x == y),
            ):
                groups.append((
                    f"logic-{op}-{int(a)}-{int(b)}", "boolean_logic",
                    f"What is {a} {symbol} {b}? Answer True or False.",
                    f"ما نتيجة {a} {symbol} {b}؟ أجب True أو False.",
                    str(fn(a, b)),
                ))
    for value in (False, True):
        groups.append((
            f"logic-not-{int(value)}", "boolean_logic",
            f"What is not {value}? Answer True or False.",
            f"ما نفي {value}؟ أجب True أو False.",
            str(not value),
        ))

    words = [
        "alpha", "bravo", "cairo", "delta", "echo", "fable", "gamma", "hotel",
        "india", "joker", "kilo", "lemon", "mango", "noble", "omega", "piano",
        "queen", "river", "solar", "tango", "ultra", "vivid", "whale", "xenon",
        "youth", "zebra", "cloud", "green", "stone", "light", "music", "world",
    ]
    for word in words:
        groups.extend([
            (f"string-reverse-{word}", "string_transform", f"Reverse this string: {word}", f"اعكس ترتيب أحرف النص: {word}", word[::-1]),
            (f"string-upper-{word}", "string_transform", f"Convert this string to uppercase: {word}", f"حوّل النص إلى أحرف كبيرة: {word}", word.upper()),
            (f"string-length-{word}", "string_transform", f"How many characters are in {word}?", f"كم عدد أحرف الكلمة {word}؟", str(len(word))),
        ])

    for a in range(10):
        for b in range(10):
            groups.extend([
                (f"code-add-{a}-{b}", "python_output", f"What does print({a} + {b}) output?", f"ما ناتج تنفيذ print({a} + {b})؟", str(a + b)),
                (f"code-mul-{a}-{b}", "python_output", f"What does print({a} * {b}) output?", f"ما ناتج تنفيذ print({a} * {b})؟", str(a * b)),
                (f"code-sub-{a}-{b}", "python_output", f"What does print({a} - {b}) output?", f"ما ناتج تنفيذ print({a} - {b})؟", str(a - b)),
                (f"code-mod-{a}-{b}", "python_output", f"What does print({a} % ({b} + 1)) output?", f"ما ناتج تنفيذ print({a} % ({b} + 1))؟", str(a % (b + 1))),
            ])
    return groups


def build_splits(seed=42):
    splits = {"train": [], "validation": [], "test": []}
    for key, category, en, ar, answer in task_groups():
        split = split_for(key, seed)
        for language, prompt in (("en", en), ("ar", ar)):
            splits[split].append({
                "messages": [
                    {"role": "user", "content": prompt},
                    {"role": "assistant", "content": answer},
                ],
                "task_id": key,
                "source": "HighNode deterministic multi-domain generator v1",
                "license": "CC0-1.0",
                "language": language,
                "split": split,
                "category": category,
            })
    rng = random.Random(seed)
    for rows in splits.values():
        rng.shuffle(rows)
    return splits


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    root = Path(args.output_dir)
    root.mkdir(parents=True, exist_ok=True)
    splits = build_splits(args.seed)
    counts = {}
    for name, rows in splits.items():
        (root / f"{name}.jsonl").write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows),
            encoding="utf-8",
        )
        counts[name] = len(rows)

    tokenizer_text = []
    for row in splits["train"]:
        tokenizer_text.extend(message["content"] for message in row["messages"])
    (root / "tokenizer-corpus.txt").write_text("\n".join(tokenizer_text) + "\n", encoding="utf-8")

    evaluation = []
    for index, row in enumerate(splits["test"], 1):
        evaluation.append({
            "id": f"multi-{index:05d}",
            "category": f"{row['language']}_{row['category']}",
            "prompt": row["messages"][0]["content"],
            "reference": row["messages"][1]["content"],
        })
    (root / "evaluation.jsonl").write_text(
        "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in evaluation),
        encoding="utf-8",
    )
    category_counts = {}
    for split_name, rows in splits.items():
        category_counts[split_name] = {}
        for row in rows:
            key = f"{row['language']}_{row['category']}"
            category_counts[split_name][key] = category_counts[split_name].get(key, 0) + 1

    report = {
        "generator": "highnode_multidomain_v1",
        "seed": args.seed,
        "license": "CC0-1.0",
        "source": "deterministic rules and fixed vocabulary in this repository",
        "task_groups": len(task_groups()),
        "records_by_split": counts,
        "records_by_language_category": category_counts,
        "evaluation_cases": len(evaluation),
        "languages": ["ar", "en"],
        "categories": ["arithmetic", "boolean_logic", "string_transform", "python_output"],
        "warning": "Small synthetic exact-answer tasks only. Not natural-language pretraining, factual knowledge, broad reasoning, or a general assistant.",
    }
    (root / "generation_manifest.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
