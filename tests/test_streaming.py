import unittest

from training.streaming import validate_streaming_options


class StreamingOptionsTests(unittest.TestCase):
    def test_streaming_requires_positive_step_budget(self):
        for value in (None, 0, -1):
            with self.subTest(max_steps=value):
                with self.assertRaisesRegex(ValueError, "streaming_requires_positive_max_steps"):
                    validate_streaming_options(True, value)

    def test_streaming_accepts_bounded_run(self):
        validate_streaming_options(True, 25)

    def test_streaming_resume_is_rejected_until_state_restore_is_validated(self):
        with self.assertRaisesRegex(ValueError, "streaming_checkpoint_resume_not_yet_validated"):
            validate_streaming_options(True, 25, "latest")

    def test_non_streaming_defaults_remain_valid(self):
        validate_streaming_options(False, None)
        validate_streaming_options(False, 10)

    def test_non_streaming_rejects_invalid_explicit_budget(self):
        with self.assertRaisesRegex(ValueError, "max_steps_must_be_positive"):
            validate_streaming_options(False, 0)


if __name__ == "__main__":
    unittest.main()
