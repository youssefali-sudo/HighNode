"""Build a deterministically initialized HighNode Llama-family checkpoint."""
import argparse
import hashlib
import json
import random
from pathlib import Path

from supy_ai.model_config import count_model_parameters

MODEL_KEYS = {
    "vocab_size", "hidden_size", "intermediate_size", "num_hidden_layers",
    "num_attention_heads", "num_key_value_heads", "max_position_embeddings",
    "rms_norm_eps", "rope_theta", "bos_token_id", "eos_token_id",
    "pad_token_id", "tie_word_embeddings",
}


def validate_model_config(data):
    if not isinstance(data, dict):
        raise ValueError("model_config_must_be_object")
    count_model_parameters(data)
    vocab_size = data["vocab_size"]
    for key in ("bos_token_id", "eos_token_id", "pad_token_id"):
        if key in data:
            token_id = data[key]
            if not isinstance(token_id, int) or isinstance(token_id, bool):
                raise ValueError(f"invalid_token_id:{key}")
            if not 0 <= token_id < vocab_size:
                raise ValueError(f"token_id_outside_vocabulary:{key}")
    present_ids = [
        data[key] for key in ("bos_token_id", "eos_token_id", "pad_token_id")
        if key in data
    ]
    if len(present_ids) != len(set(present_ids)):
        raise ValueError("special_token_ids_must_be_distinct")
    context = data.get("max_position_embeddings")
    if not isinstance(context, int) or isinstance(context, bool) or context < 8:
        raise ValueError("invalid_max_position_embeddings")
    return data


def build(path, seed=42):
    try:
        import torch
        from transformers import LlamaConfig, LlamaForCausalLM
    except ImportError as exc:
        raise RuntimeError("Install training extras") from exc
    random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    validate_model_config(data)
    config = LlamaConfig(**{key: value for key, value in data.items() if key in MODEL_KEYS})
    config.use_cache = True
    model = LlamaForCausalLM(config)
    model.eval()
    return model, data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    try:
        model, source_config = build(args.config, args.seed)
        parameter_count = sum(parameter.numel() for parameter in model.parameters())
    except (OSError, json.JSONDecodeError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(output, safe_serialization=True)
    manifest = {
        "project": "HighNode",
        "model": source_config.get("model_name", "HighNode n-1"),
        "status": "random_initialization_not_trained",
        "weights_format": "safetensors",
        "seed": args.seed,
        "parameter_count": parameter_count,
        "config": str(Path(args.config)),
        "config_sha256": hashlib.sha256(Path(args.config).read_bytes()).hexdigest(),
        "training_performed": False,
        "warning": "These weights are initialization-only and must not be presented as a trained assistant.",
    }
    (output / "highnode_checkpoint_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
