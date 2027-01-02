import json
import tempfile
import unittest
from pathlib import Path

from training.count_corpus_tokens import count_jsonl


class FakeTokenizer:
    eos_token = "<eos>"

    def __call__(self, text, truncation=False, max_length=None):
        ids = list(range(len(text.split())))
        if truncation and max_length is not None:
            ids = ids[:max_length]
        return {"input_ids": ids}


class CorpusTokenCountTests(unittest.TestCase):
    def test_counts_full_and_post_truncation_tokens(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "train.jsonl"
            row = {
                "messages": [
                    {"role": "user", "content": "one two"},
                    {"role": "assistant", "content": "three four five"},
                ],
                "source": "fixture",
                "license": "CC0-1.0",
                "split": "train",
            }
            path.write_text(json.dumps(row) + "\n", encoding="utf-8")
            result = count_jsonl(path, FakeTokenizer(), max_length=5)
            self.assertEqual(result["records"], 1)
            self.assertEqual(result["untruncated_input_tokens"], 8)
            self.assertEqual(result["post_truncation_input_tokens"], 5)

    def test_rejects_invalid_records(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "train.jsonl"
            path.write_text("not-json\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid_json"):
                count_jsonl(path, FakeTokenizer())


if __name__ == "__main__":
    unittest.main()
