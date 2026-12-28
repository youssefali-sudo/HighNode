# Publish the verified SUPY-AI checkpoint

The model repository is already created at https://huggingface.co/Aayg5frs/SUPY-AI. The EXP-005 training artifact is retained in GitHub Actions until 2027-01-27.

## One-time setup: add a Hugging Face token to GitHub Actions

The connected Hugging Face session used in ChatGPT cannot be passed into GitHub Actions. Create a **new** Hugging Face fine-grained token and keep it private:

1. Open https://huggingface.co/settings/tokens.
2. Create a fine-grained token with write access only to the model repository `Aayg5frs/SUPY-AI`.
3. In GitHub, open https://github.com/youssefali-sudo/SUPY-AI/settings/secrets/actions.
4. Add a repository secret named exactly `HF_TOKEN` and paste the token value into GitHub's secret field. Never paste it into chat, source code, or a commit.

If an older token was ever pasted into a chat or public file, revoke it and do not reuse it.

## Run the publisher

1. Open https://github.com/youssefali-sudo/SUPY-AI/actions/workflows/publish-huggingface.yml.
2. Choose **Run workflow**.
3. Keep the defaults:
   - Source run: `52266041556`
   - Artifact: `supy-ai-multidomain-research-checkpoint`
   - Model repo: `Aayg5frs/SUPY-AI`
4. Start the workflow and wait for the validation and upload steps to finish.

The workflow downloads the existing artifact from the selected run, extracts only inference files, validates the safetensors checkpoint and config, calculates SHA-256 checksums, and uploads the clean export. It intentionally excludes optimizer state, RNG state, trainer state, raw datasets and intermediate checkpoints.

## What will be published

- `model.safetensors`
- `config.json`
- `generation_config.json`
- `tokenizer.json`
- `tokenizer_config.json`
- `special_tokens_map.json`
- `chat_template.jinja`
- `supy_training_run.json`
- `SHA256SUMS.txt`

## Research limitations

This is EXP-005: 3,082,496 parameters, random initialization, 10 CPU epochs, and a 55.58% exact-match result on a small synthetic held-out task suite. It is not a general-purpose assistant and is not the planned 10.093B architecture. The 10B design remains a blueprint. No production inference endpoint is included.

The model weights and synthetic dataset licensing must be explicitly decided before adding a model license tag. The repository source-code license does not automatically settle the weights' licensing.
