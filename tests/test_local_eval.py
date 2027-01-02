import json
import tempfile
import unittest
from pathlib import Path

from evaluation.local_eval import (
    accepted_answer, evaluate, load_cases, normalize_answer, token_f1, wilson_interval,
)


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
    def test_normalization_is_case_whitespace_and_punctuation_insensitive(self):
        self.assertEqual(normalize_answer("  HELLO,\n WORLD! "), "hello world")

    def test_normalization_handles_arabic_digits_and_diacritics(self):
        self.assertEqual(normalize_answer("  ١٢٣  "), "123")
        self.assertEqual(normalize_answer("مُحَمَّد"), "محمد")
        self.assertEqual(normalize_answer("سـلام"), "سلام")

    def test_curated_alternative_is_accepted_even_when_not_identical_to_reference(self):
        case = {
            "reference": "القاهرة",
            "acceptable_answers": ["مدينة القاهرة", "Cairo"],
        }
        self.assertTrue(accepted_answer("Cairo", case))
        self.assertTrue(accepted_answer("مدينة القاهرة", case))
        self.assertFalse(accepted_answer("الإسكندرية", case))

    def test_numeric_tasks_accept_clear_final_scalar_with_formatting(self):
        case = {"category": "ar_arithmetic", "reference": "4"}
        self.assertTrue(accepted_answer("The answer is:\\n4.", case))
        self.assertTrue(accepted_answer("٤", case))
        self.assertFalse(accepted_answer("I think 4 but maybe 5", case))

    def test_boolean_tasks_accept_arabic_and_english_equivalent_labels(self):
        case = {"category": "ar_boolean_logic", "reference": "صحيح"}
        self.assertTrue(accepted_answer("The answer is true", case))
        self.assertTrue(accepted_answer("صواب", case))
        self.assertFalse(accepted_answer("false", case))

    def test_string_transform_remains_strict_about_content(self):
        case = {"category": "en_string_transform", "reference": "hello world"}
        self.assertTrue(accepted_answer("HELLO WORLD!", case))
        self.assertFalse(accepted_answer("hello there world", case))

    def test_token_f1_is_a_partial_overlap_diagnostic(self):
        self.assertGreater(token_f1("القاهرة عاصمة مصر", "عاصمة مصر"), 0.0)
        self.assertLess(token_f1("القاهرة عاصمة مصر", "عاصمة مصر"), 1.0)
        self.assertEqual(token_f1("إجابة مختلفة", "مرجع آخر"), 0.0)

    def test_load_cases_rejects_unknown_fields(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cases.jsonl"
            path.write_text(json.dumps({
                "prompt": "question", "reference": "answer", "secret": "unexpected"
            }) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unknown_fields"):
                load_cases(path)

    def test_load_cases_rejects_invalid_alternatives(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cases.jsonl"
            path.write_text(json.dumps({
                "prompt": "question", "reference": "answer", "acceptable_answers": "not-a-list"
            }) + "\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid_acceptable_answers"):
                load_cases(path)

    def test_load_cases_rejects_empty_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.jsonl"
            path.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "evaluation_set_is_empty"):
                load_cases(path)

    def test_evaluate_reports_acceptance_and_overlap_separately(self):
        cases = [
            {"id": "a", "category": "arithmetic", "prompt": "2+2?", "reference": "4"},
            {"id": "b", "category": "language", "prompt": "capital?", "reference": "القاهرة",
             "acceptable_answers": ["Cairo"]},
        ]
        report = evaluate(FakeRuntime([" 4 ", "Cairo"]), cases)
        self.assertEqual(report["cases"], 2)
        self.assertEqual(report["accepted_answers"], 2)
        self.assertEqual(report["accepted_answer_rate"], 1.0)
        self.assertEqual(report["normalized_exact_matches"], 1)
        self.assertEqual(report["exact_match_rate"], 0.5)
        self.assertEqual(report["normalized_exact_match_rate"], 0.5)
        self.assertEqual(report["by_category"]["language"]["accepted_answers"], 1)
        self.assertNotIn("prompt", report["per_case"][0])
        self.assertNotIn("prediction", report["per_case"][0])

    def test_wilson_interval_is_bounded_and_widens_for_small_samples(self):
        lower, upper = wilson_interval(1, 3)
        self.assertGreaterEqual(lower, 0.0)
        self.assertLessEqual(upper, 1.0)
        self.assertLess(lower, 1 / 3)
        self.assertGreater(upper, 1 / 3)
        self.assertEqual(wilson_interval(10, 10), [0.72246, 1.0])
        with self.assertRaisesRegex(ValueError, "interval_requires_positive_total"):
            wilson_interval(0, 0)

    def test_evaluate_reports_language_slices_and_confidence_intervals(self):
        cases = [
            {"category": "ar_arithmetic", "prompt": "سؤال", "reference": "4"},
            {"category": "ar_arithmetic", "prompt": "سؤال", "reference": "5"},
            {"category": "en_arithmetic", "prompt": "question", "reference": "6"},
            {"category": "en_python_output", "prompt": "question", "reference": "7"},
        ]
        report = evaluate(FakeRuntime(["4", "wrong", "6", "wrong"]), cases)
        self.assertEqual(report["by_language"]["ar"]["cases"], 2)
        self.assertEqual(report["by_language"]["ar"]["accepted_answers"], 1)
        self.assertEqual(report["by_language"]["en"]["cases"], 2)
        self.assertEqual(report["by_language"]["en"]["accepted_answers"], 1)
        self.assertEqual(report["by_category"]["ar_arithmetic"]["cases"], 2)
        self.assertEqual(len(report["accepted_answer_wilson_95_ci"]), 2)
        self.assertEqual(len(report["by_language"]["ar"]["accepted_answer_wilson_95_ci"]), 2)

    def test_evaluate_uses_chat_format_for_chat_runtime(self):
        cases = [{"prompt": "احسب ٢ + ٢", "reference": "4"}]
        runtime = ChatFormattedFakeRuntime(["4"])
        report = evaluate(runtime, cases, {"max_new_tokens": 16, "temperature": 0})
        self.assertEqual(report["accepted_answers"], 1)
        self.assertEqual(runtime.messages, [[{"role": "user", "content": "احسب ٢ + ٢"}]])

    def test_evaluate_rejects_non_text_runtime_output(self):
        cases = [{"prompt": "question", "reference": "answer"}]
        with self.assertRaisesRegex(TypeError, "runtime_output_must_be_text"):
            evaluate(FakeRuntime([None]), cases)


if __name__ == "__main__":
    unittest.main()
