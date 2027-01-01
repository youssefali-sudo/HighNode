"""Parameter accounting for the HighNode Llama-family research configuration."""
import argparse
import json
from pathlib import Path


def count_model_parameters(config):
    required = (
        "vocab_size", "hidden_size", "intermediate_size",
        "num_hidden_layers", "num_attention_heads", "num_key_value_heads",
    )
    missing = [key for key in required if key not in config]
    if missing:
        raise ValueError("missing_config_fields:" + ",".join(missing))

    vocab = config["vocab_size"]
    hidden = config["hidden_size"]
    intermediate = config["intermediate_size"]
    layers = config["num_hidden_layers"]
    heads = config["num_attention_heads"]
    kv_heads = config["num_key_value_heads"]
    for name, value in (("vocab_size", vocab), ("hidden_size", hidden),
                        ("intermediate_size", intermediate), ("num_hidden_layers", layers),
                        ("num_attention_heads", heads), ("num_key_value_heads", kv_heads)):
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError(f"invalid_positive_integer:{name}")
    if hidden % heads:
        raise ValueError("hidden_size_must_be_divisible_by_num_attention_heads")
    if heads % kv_heads:
        raise ValueError("num_attention_heads_must_be_divisible_by_num_key_value_heads")

    head_dim = hidden // heads
    kv_width = kv_heads * head_dim
    tied = bool(config.get("tie_word_embeddings", False))
    embedding = vocab * hidden
    output_head = 0 if tied else vocab * hidden
    attention_per_layer = (hidden * hidden) * 2 + (hidden * kv_width) * 2
    mlp_per_layer = 3 * hidden * intermediate
    norms_per_layer = 2 * hidden
    final_norm = hidden
    attention = layers * attention_per_layer
    mlp = layers * mlp_per_layer
    norms = layers * norms_per_layer + final_norm
    total = embedding + output_head + attention + mlp + norms

    return {
        "method": "llama_dense_no_bias_estimate_v1",
        "parameters": total,
        "billions": total / 1_000_000_000,
        "components": {
            "token_embeddings": embedding,
            "output_head": output_head,
            "attention": attention,
            "mlp": mlp,
            "normalization": norms,
        },
        "assumptions": {
            "attention_head_dimension": head_dim,
            "kv_width": kv_width,
            "tied_word_embeddings": tied,
            "biases": False,
            "excludes_non_parameter_buffers": True,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", required=True)
    parser.add_argument("--min-parameters", type=int)
    parser.add_argument("--max-parameters", type=int)
    args = parser.parse_args()
    try:
        config = json.loads(Path(args.config).read_text(encoding="utf-8"))
        result = count_model_parameters(config)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    total = result["parameters"]
    if args.min_parameters is not None and total < args.min_parameters:
        return 1
    if args.max_parameters is not None and total > args.max_parameters:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
