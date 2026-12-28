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


class ChatFormattedFakeRuntime:
    def __init__(self, outputs):
        self.outputs = iter(outputs)
        self.messages = []

    def generate_messages(self, messages, **kwargs):
        self.messages.append(messages)
        return next(self.outputs)


class LocalEvaluationTests(unittest.TestCase):
    def test_normalization_is_case_and_whitespace_insensitive(self):
        self.assertEqual(normalize_answer("  HELLO\n  WORLD "), "hello world")

    def test_normalization_handles_arabic_digits_and_diacritics(self):
        self.assertEqual(normalize_answer("  ١٢٣  "), "123")
        self.assertEqual(normalize_answer("مُحَمَّد"), "محمد")
        self.assertEqual(normalize_answer("سـلام"), "سلام")

    def test_load_cases_rejects_unknown_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cases.jsonl"
            path.write_text(json.dumps({
                "prompt": "question", "reference": "answer", "secret": "unexpected"
            }) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unknown_fields"):
                load_cases(path)

    def test_load_cases_rejects_empty_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.jsonl"
            path.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "evaluation_set_is_empty"):
                load_cases(path)

    def test_evaluate_reports_overall_and_category_exact_match(self):
        cases = [
            {"id": "a", "category": "arithmetic", "prompt": "2+2?", "reference": "4"},
            {"id": "b", "category": "arithmetic", "prompt": "3+3?", "reference": "6"},
            {"id": "c", "category": "language", "prompt": "hello", "reference": "hi"},
        ]
        report = evaluate(FakeRuntime([" 4 ", "wrong", "HI "]), cases)
        self.assertEqual(report["cases"], 3)
        self.assertEqual(report["exact_matches"], 2)
        self.assertAlmostEqual(report["exact_match_rate"], 2 / 3)
        self.assertEqual(report["by_category"]["arithmetic"]["cases"], 2)
        self.assertEqual(report["by_category"]["arithmetic"]["exact_matches"], 1)
        self.assertEqual(report["by_category"]["language"]["exact_match_rate"], 1.0)
        self.assertNotIn("prompt", report["per_case"][0])
        self.assertNotIn("prediction", report["per_case"][0])

    def test_evaluate_uses_chat_format_for_chat_runtime(self):
        cases = [{"prompt": "احسب ٢ + ٢", "reference": "4"}]
        runtime = ChatFormattedFakeRuntime(["4"])
        report = evaluate(runtime, cases, {"max_new_tokens": 16, "temperature": 0})
        self.assertEqual(report["exact_matches"], 1)
        self.assertEqual(runtime.messages, [[{"role": "user", "content": "احسب ٢ + ٢"}]])

    def test_evaluate_rejects_non_text_runtime_output(self):
        cases = [{"prompt": "question", "reference": "answer"}]
        with self.assertRaisesRegex(TypeError, "runtime_output_must_be_text"):
            evaluate(FakeRuntime([None]), cases)


if __name__ == "__main__":
    unittest.main()
