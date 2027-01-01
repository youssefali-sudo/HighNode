# Publish HighNode Tiny on Hugging Face

This folder documents the model-card metadata and the manual upload path. The GitHub integration used for this preparation does not have a Hugging Face account connection, so it cannot create or upload to a Hub repository on your behalf.

## 1. Create a model repository

1. Sign in to Hugging Face.
2. Create a new **Model** repository.
3. Suggested name: `supy-ai-tiny-research`.
4. Choose public or private deliberately. Public is useful for discovery, but the model card must remain explicit about the experimental limitations.
5. Do not select a pretrained base model.

## 2. Upload the clean export

Upload the contents of the clean export directory at the repository root (not the containing folder). Required files:

- `README.md` — use this model card.
- `config.json`
- `generation_config.json`
- `model.safetensors`
- `tokenizer.json`
- `tokenizer_config.json`
- `special_tokens_map.json`
- `chat_template.jinja`
- `supy_training_run.json`
- `training-summary.json`
- `evaluation-report.json`

Do not upload optimizer state, intermediate checkpoints, raw test data, or the full 79 MB GitHub Actions ZIP.

## 3. Verify after upload

- Confirm the Hub file browser shows `model.safetensors` and all tokenizer/config files at the repository root.
- Open the model card and verify the evaluation and limitations are visible.
- Run the Transformers loading snippet from a clean Python environment.
- Check that the model reports 3,082,496 parameters and a 128-token context.
- Do not advertise it as a capable general assistant.

## 4. Important licensing gate

The source repository is GPL-3.0-or-later, but the project has not yet explicitly assigned separate terms to the trained weights and synthetic dataset. Keep the model card's licensing notice until the owner makes and documents that decision. Do not select an SPDX model license by guesswork.
