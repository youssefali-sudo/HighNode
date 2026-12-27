"""Build a randomly initialized SUPY Llama-family model from a validated local config."""
import argparse
import json
from pathlib import Path

from supy_ai.model_config import count_model_parameters


MODEL_KEYS = {
    "vocab_size",
    "hidden_size",
    "intermediate_size",
    "num_hidden_layers",
    "num_attention_heads",
    "num_key_value_heads",
    "max_position_embeddings",
    "rms_norm_eps",
    "rope_theta",
    "bos_token_id",
    "eos_token_id",
    "pad_token_id",
    "tie_word_embeddings",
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


def build(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    validate_model_config(data)
    try:
        from transformers import LlamaConfig, LlamaForCausalLM
    except ImportError as exc:
        raise RuntimeError("Install training extras") from exc
    config = LlamaConfig(**{key: value for key, value in data.items() if key in MODEL_KEYS})
    config.use_cache = False
    return LlamaForCausalLM(config)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    try:
        model = build(args.config)
        parameter_count = sum(parameter.numel() for parameter in model.parameters())
    except (OSError, json.JSONDecodeError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(output, safe_serialization=True)
    print(json.dumps({
        "output": str(output),
        "parameters": parameter_count,
        "status": "random_initialization_not_a_trained_model",
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
