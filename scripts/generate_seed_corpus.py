"""Generate the committed, original HighNode synthetic seed corpus deterministically."""
import json
from pathlib import Path

WORDS = [
    "highnode", "learning", "arabic", "model", "science", "reasoning",
    "token", "dataset", "engine", "future", "kernel", "vector",
    "matrix", "system", "signal", "memory",
]
SPLITS = {"train": 512, "validation": 64, "test": 64}


def make_record(index, split):
    kind = index % 4
    offset = 1 if split == "validation" else 0
    language = "ar" if (index // 4 + offset) % 2 == 0 else "en"

    if kind == 0:
        operation = (index // 4) % 4
        a = 21 + (index * 17) % 179
        b = 1 + (index * 11) % 37
        if operation == 3:
            a = b * (2 + index % 19)
            result = a // b
        elif operation == 0:
            result = a + b
        elif operation == 1:
            result = a - b
        else:
            result = a * b
        symbol = ["+", "-", "*", "/"][operation]
        question = (
            f"احسب بدقة {a} {symbol} {b}. أعد الناتج العددي فقط."
            if language == "ar"
            else f"Calculate exactly {a} {symbol} {b}. Return only the numeric result."
        )
        answer, category = str(result), "arithmetic"

    elif kind == 1:
        operation = ["AND", "OR", "XOR"][(index // 4) % 3]
        left = index % 2 == 0
        right = (index // 2) % 2 == 0
        result = (
            left and right if operation == "AND"
            else left or right if operation == "OR"
            else left != right
        )
        question = (
            f"قيمة A={'صحيح' if left else 'خطأ'} وقيمة B={'صحيح' if right else 'خطأ'}. "
            f"احسب A {operation} B وأجب بكلمة واحدة."
            if language == "ar"
            else f"A={'true' if left else 'false'} and B={'true' if right else 'false'}. "
                 f"Evaluate A {operation} B and answer with one word."
        )
        answer = ("صحيح" if result else "خطأ") if language == "ar" else ("true" if result else "false")
        category = "boolean_logic"

    elif kind == 2:
        word = WORDS[(index * 7 + index // 16) % len(WORDS)]
        operation = (index // 4) % 3
        if operation == 0:
            question = (
                f"حوّل النص إلى أحرف كبيرة فقط: {word}"
                if language == "ar" else f"Convert the text to uppercase only: {word}"
            )
            answer = word.upper()
        elif operation == 1:
            question = (
                f"حوّل النص إلى أحرف صغيرة فقط: {word.upper()}"
                if language == "ar" else f"Convert the text to lowercase only: {word.upper()}"
            )
            answer = word
        else:
            question = (
                f"اعكس ترتيب أحرف النص دون إضافة شرح: {word}"
                if language == "ar" else f"Reverse the characters without explanation: {word}"
            )
            answer = word[::-1]
        category = "string_transform"

    else:
        a, b = 2 + (index * 5) % 31, 3 + (index * 7) % 29
        operation = (index // 4) % 3
        expression = [f"{a} + {b}", f"{a} * {b}", f"{a} ** 2 - {b}"][operation]
        result = [a + b, a * b, a * a - b][operation]
        question = (
            f"ما ناتج تشغيل كود Python التالي؟ أعد قيمة الطباعة فقط:\\nprint({expression})"
            if language == "ar"
            else f"What is the output of this Python code? Return only the printed value:\\nprint({expression})"
        )
        answer, category = str(result), "python_output"

    return {
        "messages": [{"role": "user", "content": question}, {"role": "assistant", "content": answer}],
        "source": f"highnode-synthetic-{split}",
        "license": "CC0-1.0",
        "language": language,
        "split": split,
        "category": category,
        "task_id": f"hn-{split}-{index + 1:05d}",
    }


def main():
    destination = Path("data/seed")
    destination.mkdir(parents=True, exist_ok=True)
    for split, count in SPLITS.items():
        path = destination / f"{split}.jsonl"
        with path.open("w", encoding="utf-8", newline="\\n") as stream:
            for index in range(count):
                stream.write(json.dumps(make_record(index, split), ensure_ascii=False, separators=(",", ":")) + "\\n")
        print(f"{path}: {count} records")


if __name__ == "__main__":
    main()
