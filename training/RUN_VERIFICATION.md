# Verifying a saved training run

After training, the run manifest records the SHA-256 and byte size of each
supported model weight file (single-file or indexed sharded safetensors/PyTorch
weights). The output directory also contains the cumulative token ledger.

Verify both before reporting a run as a completed checkpoint:

```bash
python -m training.verify_training_run --run-dir artifacts/highnode-run
```

The verifier compares the manifest inventory with the actual weight files and
compares the manifest token totals with the persisted ledger. It reports whether
the configured token target was reached; it does not claim capability, data
rights, or hardware provenance. Keep the manifest, ledger, tokenizer, config,
and weights together as one immutable run artifact.
