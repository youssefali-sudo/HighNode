# HighNode n-1 — CPU research checkpoint (run 37)

**Status:** trained checkpoint produced and artifact verified. This is a small research model, not a general-purpose assistant release.

## Reproducibility

- GitHub Actions run: [53218376906](https://github.com/youssefali-sudo/HighNode/actions/runs/53218376906)
- Source revision: `6f9f3c68e7a22e7df048045e3f0e3c0ed4dd13b6`
- Device: CPU (no CUDA device)
- Seed: 42
- Epochs: 10
- Training examples: 4,176
- Validation examples: 528
- Model: LlamaForCausalLM, hidden size 256, 4 layers, 8 attention heads, 2 KV heads, vocabulary 512, context 128
- Parameter count: 3,082,496
- Training loss: 0.832220
- Validation loss: 0.916673
- Held-out synthetic test: 280/520 normalized exact matches (53.846%)

## Weight artifact

The run uploaded artifact `highnode-multidomain-research-checkpoint` (78,883,621 bytes; SHA-256 of ZIP: `43bda2c172906a2b77687acb47dc272e6478b74a208b7b88e2cd591c836a5b4a`). The artifact includes the safetensors checkpoint, tokenizer, dataset splits, evaluation report, and training summary.

The exported `model.safetensors` is 12,334,128 bytes. Its SHA-256 is:

`57a500fc59617a36ce20ba49fe5c3eec33ba19f93edf9a3bf9c68d531c7e6470`

The tensor file was loaded successfully with safetensors; all 39 tensors were finite, totaling 3,082,496 parameters.

## Limitations

- Training used generated synthetic bounded tasks, not a large curated natural-language corpus.
- The reported test score is only for the included 520-case synthetic evaluation set. It does not establish broad reasoning, factual accuracy, multilingual competence, or production readiness.
- This run trained from random initialization on CPU. It is not the 1B architecture configured elsewhere in this repository, and it is not GPU pretraining.
- Do not label this checkpoint as a trained 1B model or a production assistant.

## Download

The GitHub Actions artifact is available from the [run artifacts page](https://github.com/youssefali-sudo/HighNode/actions/runs/53218376906) and expires according to GitHub's artifact retention policy (currently shown as 30 days for this run).
