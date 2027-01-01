"""Conservative memory planning estimates; never allocate model tensors here."""
from supy_ai.model_config import count_model_parameters


DTYPE_BYTES = {"fp32": 4, "fp16": 2, "bf16": 2}


def estimate_memory(config, sequence_length, batch_size=1, dtype="bf16", training=False,
                    activation_factor=10.0):
    for name, value in (("sequence_length", sequence_length), ("batch_size", batch_size)):
        if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
            raise ValueError(f"invalid_positive_integer:{name}")
    if dtype not in DTYPE_BYTES:
        raise ValueError("unsupported_dtype")
    if activation_factor <= 0:
        raise ValueError("activation_factor_must_be_positive")

    model = count_model_parameters(config)
    params = model["parameters"]
    element_bytes = DTYPE_BYTES[dtype]
    weights = params * element_bytes
    gradients = params * element_bytes if training else 0
    # Adam keeps two FP32 moment tensors; mixed precision may also keep FP32 master weights.
    optimizer = params * 8 if training else 0
    master_weights = params * 4 if training and dtype != "fp32" else 0

    hidden = config["hidden_size"]
    layers = config["num_hidden_layers"]
    kv_heads = config["num_key_value_heads"]
    head_dim = hidden // config["num_attention_heads"]
    kv_cache = 2 * layers * batch_size * sequence_length * kv_heads * head_dim * element_bytes
    # A deliberately coarse planning allowance, not a measured activation peak.
    activations = (
        batch_size * sequence_length * hidden * layers * element_bytes * activation_factor
        if training else 0
    )
    subtotal = weights + gradients + optimizer + master_weights + kv_cache + activations
    # 20% headroom for allocator fragmentation, temporary buffers and runtime overhead.
    recommended = int(subtotal * 1.2)
    gib = 1024 ** 3
    return {
        "protocol": "supy_memory_estimate_v1",
        "parameters": params,
        "dtype": dtype,
        "training": training,
        "sequence_length": sequence_length,
        "batch_size": batch_size,
        "components_bytes": {
            "weights": weights,
            "gradients": gradients,
            "adam_fp32_moments": optimizer,
            "fp32_master_weights": master_weights,
            "kv_cache": kv_cache,
            "activation_allowance": activations,
        },
        "subtotal_bytes": subtotal,
        "recommended_memory_bytes": recommended,
        "recommended_memory_gib": recommended / gib,
        "assumptions": [
            "Adam optimizer state is estimated as two FP32 moments per parameter.",
            "Activation allowance is a rough multiplier, not a measured peak or guarantee.",
            "Does not model optimizer implementation, checkpointing, attention kernels, sharding, CPU offload or framework-specific buffers.",
            "Use measured peak memory on the actual training stack before selecting hardware.",
        ],
    }
