# HighNode model checkpoints

The tiny smoke config has a deterministic initialization path:

```bash
python -m pip install -e ".[training]"
python model/build_model.py --config configs/model/highnode-tiny-smoke.json --output artifacts/highnode-tiny-init --seed 42
```

This produces a Hugging Face-compatible local checkpoint with
`model.safetensors`, `config.json`, and
`highnode_checkpoint_manifest.json`. It is a random initialization, **not trained
weights** and not a useful chat model.

The GitHub Actions workflow `HighNode Tiny Initial Weights` builds and validates
the tiny initialization checkpoint, then publishes it as a 30-day workflow
artifact. It does not commit binary weights to Git history.

The 1B-class configuration is deliberately not built in ordinary CI: its
parameter memory and compute requirements are far beyond a tiny smoke test.
Do not confuse a parameter-count target or randomly initialized tensors with a
trained HighNode model.
