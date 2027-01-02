import unittest

from inference.runtime import format_chat_prompt\nfrom training.assistant_mask import (
    assistant_token_labels,
    build_chat_example,
    summarize_supervised_targets,
)


class AssistantMaskTests(unittest.TestCase):
    def test_chat_text_matches_template_order_and_eos_per_assistant_turn(self):
        example = build_chat_example([
            {"role": "system", "content": "rules"},
            {"role": "user", "content": "hello"},
            {"role": "assistant", "content": "hi"},
            {"role": "user", "content": "again"},
            {"role": "assistant", "content": "there"},
        ], eos_token="<eos>")
        self.assertEqual(
            example["text"],
            "[SYSTEM]\nrules\n[USER]\nhello\n[ASSISTANT]\nhi<eos>\n"
            "[USER]\nagain\n[ASSISTANT]\nthere<eos>\n",
        )
        self.assertEqual(len(example["assistant_spans"]), 2)
        for start, end in example["assistant_spans"]:
            self.assertEqual(example["text"][end - len("<eos>"):end], "<eos>")


    def test_inference_prompt_is_exact_training_prefix(self):
        training_messages = [
            {"role": "system", "content": "اتبع التعليمات بدقة"},
            {"role": "user", "content": "ما ناتج 7 + 5؟"},
            {"role": "assistant", "content": "12"},
        ]
        training_example = build_chat_example(training_messages, eos_token="<eos>")
        inference_messages = training_messages[:-1]

        class FallbackTokenizer:
            chat_template = None

        inference_prompt = format_chat_prompt(inference_messages, FallbackTokenizer())
        assistant_start = training_example["assistant_spans"][0][0]
        self.assertEqual(inference_prompt, training_example["text"][:assistant_start])

    def test_labels_mask_user_and_role_tokens_but_include_assistant_eos(self):
        example = build_chat_example([
            {"role": "user", "content": "ask"},
            {"role": "assistant", "content": "answer"},
        ], eos_token="!")
        text = example["text"]
        offsets = [(i, i + 1) for i in range(len(text))]
        labels = assistant_token_labels(list(range(len(text))), offsets, example["assistant_spans"])
        assistant_positions = set()
        for start, end in example["assistant_spans"]:
            assistant_positions.update(range(start, end))
        self.assertEqual(
            [i for i, label in enumerate(labels) if label != -100],
            sorted(assistant_positions),
        )
        self.assertEqual(text[example["assistant_spans"][0][1] - 1], "!")

    def test_rejects_no_assistant_tokens(self):
        with self.assertRaises(ValueError):
            assistant_token_labels([1], [(0, 1)], [])

    def test_rejects_non_dict_message_and_missing_assistant(self):
        with self.assertRaisesRegex(ValueError, "invalid_chat_message"):
            build_chat_example(["bad"])
        with self.assertRaisesRegex(ValueError, "conversation_has_no_assistant_response"):
            build_chat_example([{"role": "user", "content": "question"}])

    def test_supervised_target_report(self):
        report = summarize_supervised_targets([
            {"input_ids": [1, 2, 3, 4], "labels": [-100, -100, 3, 4]},
            {"input_ids": [1, 2], "labels": [-100, 2]},
        ])
        self.assertEqual(report["assistant_target_tokens"], 3)
        self.assertAlmostEqual(report["assistant_target_token_rate"], 0.5)

    def test_supervised_target_report_rejects_empty_target_rows(self):
        with self.assertRaisesRegex(ValueError, "examples_without_assistant_targets"):
            summarize_supervised_targets([
                {"input_ids": [1, 2], "labels": [-100, -100]}
            ])


if __name__ == "__main__":
    unittest.main()
