import json
import tempfile
import unittest
from pathlib import Path

from evaluation.compare_reports import compare_reports, exact_mcnemar_p_value


class CompareReportsTests(unittest.TestCase):
    def write_report(self, path, rows):
        path.write_text(json.dumps({"per_case": rows}), encoding="utf-8")

    def test_paired_comparison_reports_candidate_improvement(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            baseline = root / "baseline.json"
            candidate = root / "candidate.json"
            self.write_report(baseline, [
                {"id": "a", "category": "arabic", "accepted_answer": False, "normalized_exact_match": False},
                {"id": "b", "category": "code", "accepted_answer": True, "normalized_exact_match": True},
                {"id": "c", "category": "code", "accepted_answer": False, "normalized_exact_match": False},
            ])
            self.write_report(candidate, [
                {"id": "a", "category": "arabic", "accepted_answer": True, "normalized_exact_match": True},
                {"id": "b", "category": "code", "accepted_answer": True, "normalized_exact_match": True},
                {"id": "c", "category": "code", "accepted_answer": False, "normalized_exact_match": False},
            ])
            report = compare_reports(baseline, candidate)
        self.assertEqual(report["cases"], 3)
        self.assertEqual(report["accepted_answer"]["candidate_wins"], 1)
        self.assertEqual(report["accepted_answer"]["candidate_losses"], 0)
        self.assertAlmostEqual(report["accepted_answer"]["absolute_delta"], 1 / 3)
        self.assertIn("arabic", report["by_category"])

    def test_rejects_different_test_sets(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            baseline, candidate = root / "a.json", root / "b.json"
            self.write_report(baseline, [{"id": "a", "accepted_answer": True, "normalized_exact_match": True}])
            self.write_report(candidate, [{"id": "b", "accepted_answer": True, "normalized_exact_match": True}])
            with self.assertRaisesRegex(ValueError, "case_ids_do_not_match"):
                compare_reports(baseline, candidate)

    def test_exact_mcnemar_no_discordant_pairs(self):
        self.assertEqual(exact_mcnemar_p_value(0, 0), 1.0)


if __name__ == "__main__":
    unittest.main()
