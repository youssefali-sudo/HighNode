"""Generate a deterministic synthetic seed corpus with isolated held-out splits."""
import json
from pathlib import Path

WORDS = [
    "highnode", "learning", "arabic", "model", "science", "reasoning",
    "token", "dataset", "engine", "future", "kernel", "vector",
    "matrix", "system", "signal", "memory",
]
SPLITS = {"train": 512, "validation": 64, "test": 64}
SPLIT_OFFSETS = {"train": 0, "validation": 600, "test": 700}
OPERATORS = ("AND", "OR", "XOR")


def apply_operator(left, operator, right):
    if operator == "AND":
        return left and right
    if operator == "OR":
        return left or right
    return left != right


def make_record(index, split):
    content_index = index + SPLIT_OFFSETS[split]
    kind = content_index % 4
    language = "ar" if (content_index // 4) % 2 == 0 else "en"

    if kind == 0:
        operation = (content_index // 4) % 4
        b = 1 + (content_index * 104729) % 9973
        a = 21 + (content_index * 7919) % 100003
        if operation == 3:
            a = b * (2 + content_index % 19)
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
        # 81 operator trees × 32 truth assignments = 2,592 distinct tasks.
        formula_index = content_index % 81
        operators = []
        value = formula_index
        for _ in range(4):
            operators.append(OPERATORS[value % 3])
            value //= 3
        a_to_e = [bool((content_index // 81 >> bit) & 1) for bit in range(5)]
        a, b, c, d, e = a_to_e
        left = apply_operator(apply_operator(a, operators[0], b), operators[1], c)
        right = apply_operator(d, operators[3], e)
        result = apply_operator(left, operators[2], right)
        expression = (
            f"(({operators[0]} A B) {operators[1]} C) "
            f"{operators[2]} (D {operators[3]} E)"
        )
        labels = ["A", "B", "C", "D", "E"]
        values_en = ", ".join(
            f"{name}={'true' if bit else 'false'}" for name, bit in zip(labels, a_to_e)
        )
        values_ar = "، ".join(
            f"{name}={'صحيح' if bit else 'خطأ'}" for name, bit in zip(labels, a_to_e)
        )
        question = (
            f"القيم: {values_ar}. احسب التعبير المنطقي {expression}، وأجب بصحيح أو خطأ فقط."
            if language == "ar"
            else f"Values: {values_en}. Evaluate the Boolean expression {expression}; answer true or false only."
        )
        answer = ("صحيح" if result else "خطأ") if language == "ar" else ("true" if result else "false")
        category = "boolean_logic"

    elif kind == 2:
        phrase = " ".join((
            WORDS[(content_index // 256) % 16],
            WORDS[(content_index // 16) % 16],
            WORDS[content_index % 16],
        ))
        operation = (content_index // 4) % 3
        if operation == 0:
            question = (
                f"حوّل النص إلى أحرف كبيرة فقط: {phrase}"
                if language == "ar" else f"Convert the text to uppercase only: {phrase}"
            )
            answer = phrase.upper()
        elif operation == 1:
            question = (
                f"حوّل النص إلى أحرف صغيرة فقط: {phrase.upper()}"
                if language == "ar" else f"Convert the text to lowercase only: {phrase.upper()}"
            )
            answer = phrase
        else:
            question = (
                f"اعكس ترتيب أحرف النص دون إضافة شرح: {phrase}"
                if language == "ar" else f"Reverse the characters without explanation: {phrase}"
            )
            answer = phrase[::-1]
        category = "string_transform"

    else:
        a = 2 + (content_index * 7919) % 100003
        b = 3 + (content_index * 104729) % 9973
        operation = (content_index // 4) % 3
        expression = [f"{a} + {b}", f"{a} * {b}", f"{a} ** 2 - {b}"][operation]
        result = [a + b, a * b, a * a - b][operation]
        question = (
            f"ما ناتج تشغيل كود Python التالي؟ أعد قيمة الطباعة فقط:\nprint({expression})"
            if language == "ar"
            else f"What is the output of this Python code? Return only the printed value:\nprint({expression})"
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
        with path.open("w", encoding="utf-8", newline="\n") as stream:
            for index in range(count):
                stream.write(json.dumps(make_record(index, split), ensure_ascii=False, separators=(",", ":")) + "\n")
        print(f"{path}: {count} records")


if __name__ == "__main__":
    main()
