"""Load a trained HighNode checkpoint on CPU and run one real generation smoke test."""
import argparse
import hashlib
import json
from pathlib import Path

from safetensors.torch import load_file

from inference.runtime import LocalModelRuntime


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--checkpoint", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    checkpoint = Path(args.checkpoint).resolve()
    output = Path(args.output)
    weight_files = sorted(checkpoint.glob("*.safetensors"))
    if len(weight_files) != 1:
        parser.error(f"expected exactly one safetensors file, found {len(weight_files)}")
    tensors = load_file(str(weight_files[0]), device="cpu")
    if not tensors or any(not bool(tensor.isfinite().all()) for tensor in tensors.values()):
        parser.error("checkpoint contains empty or non-finite tensors")

    runtime = LocalModelRuntime(checkpoint, device="cpu")
    runtime.load()
    response = runtime.generate_messages(
        [{"role": "user", "content": "2 + 2 = ?"}],
        max_new_tokens=8,
        temperature=0,
    )
    config = json.loads((checkpoint / "config.json").read_text(encoding="utf-8"))
    manifest_path = checkpoint / "highnode_training_run.json"
    training = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}

    report = {
        "status": "inference_smoke_passed",
        "checkpoint": checkpoint.name,
        "weights_file": weight_files[0].name,
        "weights_bytes": weight_files[0].stat().st_size,
        "weights_sha256": sha256(weight_files[0]),
        "tensor_count": len(tensors),
        "parameter_count": sum(tensor.numel() for tensor in tensors.values()),
        "hidden_size": config.get("hidden_size"),
        "layers": config.get("num_hidden_layers"),
        "context_length": config.get("max_position_embeddings"),
        "device": runtime.resolved_device,
        "prompt": "2 + 2 = ?",
        "generated_text": response,
        "generation_call_completed": True,
        "training_seed": training.get("seed"),
        "training_records": training.get("train_records"),
        "validation_records": training.get("validation_records"),
        "warning": "A successful load and generation call verifies runtime compatibility only; it does not establish answer quality or general assistant capability.",
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
