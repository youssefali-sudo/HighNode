import unittest

from training.assistant_mask import assistant_token_labels, build_chat_example


class AssistantMaskTests(unittest.TestCase):
    def test_chat_text_tracks_only_assistant_content(self):
        example = build_chat_example([
            {"role": "user", "content": "hello"},
            {"role": "assistant", "content": "hi"},
        ], eos_token="<eos>")
        self.assertEqual(example["text"], "[USER]\nhello\n[ASSISTANT]\nhi\n<eos>")
        self.assertEqual(len(example["assistant_spans"]), 2)

    def test_labels_mask_user_and_role_tokens(self):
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

    def test_rejects_no_assistant_tokens(self):
        with self.assertRaises(ValueError):
            assistant_token_labels([1], [(0, 1)], [])


if __name__ == "__main__":
    unittest.main()
