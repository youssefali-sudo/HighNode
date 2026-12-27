import json
import tempfile
import unittest
from pathlib import Path

from evaluation.local_eval import evaluate, load_cases, normalize_answer


class FakeRuntime:
    def __init__(self, outputs):
        self.outputs = iter(outputs)

    def generate(self, prompt, **kwargs):
        return next(self.outputs)


class LocalEvaluationTests(unittest.TestCase):
    def test_normalization(self):
        self.assertEqual(normalize_answer("  HELLO\\nWorld "), "hello world")

    def test_exact_match_and_category_report(self):
        cases = [
            {"id": "a", "category": "arabic", "prompt": "س", "reference": "أهلا"},
            {"id": "b", "category": "code", "prompt": "p", "reference": "print(1)"},
        ]
        report = evaluate(FakeRuntime(["أهلا", "print(2)"]), cases)
        self.assertEqual(report["cases"], 2)
        self.assertEqual(report["exact_matches"], 1)
        self.assertEqual(report["by_category"]["arabic"]["exact_match_rate"], 1.0)
        self.assertEqual(report["by_category"]["code"]["exact_match_rate"], 0.0)
        self.assertNotIn("prompt", report["per_case"][0])

    def test_load_cases_rejects_unknown_fields(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "eval.jsonl"
            path.write_text(json.dumps({"prompt": "x", "reference": "y", "answer": "z"}) + "\\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unknown_fields"):
                load_cases(path)

    def test_load_cases_rejects_empty_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "eval.jsonl"
            path.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "evaluation_set_is_empty"):
                load_cases(path)


if __name__ == "__main__":
    unittest.main()
