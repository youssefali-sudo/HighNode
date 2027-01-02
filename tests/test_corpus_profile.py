import json
import tempfile
import unittest
from pathlib import Path

from training.corpus_profile import profile_corpora


class CorpusProfileTests(unittest.TestCase):
    def write_rows(self, root, rows):
        path = root / "corpus.jsonl"
        path.write_text(
            "".join(json.dumps(row, ensure_ascii=False) + "\\n" for row in rows),
            encoding="utf-8",
        )
        return path

    def row(self, language="ar", category="arithmetic", split="train", source="fixture"):
        return {
            "messages": [
                {"role": "user", "content": "احسب 2 + 2"},
                {"role": "assistant", "content": "4"},
            ],
            "source": source,
            "license": "CC0-1.0",
            "language": language,
            "split": split,
            "category": category,
        }

    def test_reports_multidimensional_distribution_and_hash(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = self.write_rows(root, [
                self.row(),
                self.row(language="en", category="python_output", split="validation"),
            ])
            report = profile_corpora([path])
            self.assertEqual(report["totals"]["records"], 2)
            self.assertEqual(report["distributions"]["language"], {"ar": 1, "en": 1})
            self.assertEqual(report["distributions"]["category"], {
                "arithmetic": 1, "python_output": 1
            })
            self.assertEqual(len(report["files"][0]["sha256"]), 64)
            self.assertEqual(report["totals"]["assistant_characters"], 2)

    def test_rejects_blank_lines_and_empty_files(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            path = root / "blank.jsonl"
            path.write_text("\\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "blank_record"):
                profile_corpora([path])
            empty = root / "empty.jsonl"
            empty.write_text("", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "empty_corpus_file"):
                profile_corpora([empty])


if __name__ == "__main__":
    unittest.main()
