import tempfile
import unittest
from pathlib import Path

from training.token_ledger import (
    combine_totals, empty_totals, load_ledger, write_ledger,
)


class TokenLedgerTests(unittest.TestCase):
    def test_checkpoint_round_trip_and_resume_accumulation(self):
        with tempfile.TemporaryDirectory() as directory:
            current = empty_totals()
            current["training_input_tokens_consumed"] = 120
            current["training_supervised_tokens_consumed"] = 90
            current["training_microbatches"] = 4
            write_ledger(directory, 10, current)
            restored = load_ledger(directory)
            self.assertEqual(restored["global_step"], 10)
            next_run = empty_totals()
            next_run["training_input_tokens_consumed"] = 80
            next_run["training_supervised_tokens_consumed"] = 60
            next_run["training_microbatches"] = 3
            cumulative = combine_totals(restored["totals"], next_run)
            self.assertEqual(cumulative["training_input_tokens_consumed"], 200)
            write_ledger(directory, 17, cumulative)
            self.assertEqual(load_ledger(directory)["totals"], cumulative)

    def test_missing_ledger_is_not_fabricated(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertIsNone(load_ledger(directory))

    def test_rejects_corrupt_or_negative_ledger(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "highnode_token_ledger.json"
            path.write_text('{"format":"highnode_token_ledger_v1","global_step":1,"totals":{"training_input_tokens_consumed":-1,"training_supervised_tokens_consumed":0,"training_microbatches":0}}')
            with self.assertRaisesRegex(ValueError, "invalid_training_token_ledger_field"):
                load_ledger(directory)

    def test_rejects_invalid_additions(self):
        with self.assertRaises(ValueError):
            combine_totals(empty_totals(), {"training_input_tokens_consumed": -1})


if __name__ == "__main__":
    unittest.main()
