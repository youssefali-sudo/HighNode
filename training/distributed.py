"""Pure validation helpers for distributed training configuration."""
import json
from pathlib import Path

FSDP_STRATEGIES = {"full_shard", "shard_grad_op", "hybrid_shard"}
FSDP_CONFIG_KEYS = {
    "fsdp_auto_wrap_policy",
    "fsdp_backward_prefetch",
    "fsdp_forward_prefetch",
    "fsdp_offload_params",
    "fsdp_sharding_strategy",
    "fsdp_state_dict_type",
    "fsdp_transformer_layer_cls_to_wrap",
    "fsdp_use_orig_params",
}


def load_fsdp_config(path):
    if path is None:
        return None
    try:
        config = json.loads(Path(path).read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError("invalid_fsdp_config_json") from exc
    if not isinstance(config, dict):
        raise ValueError("fsdp_config_must_be_object")
    unknown = set(config) - FSDP_CONFIG_KEYS
    if unknown:
        raise ValueError("unsupported_fsdp_config_keys:" + ",".join(sorted(unknown)))
    if "fsdp_use_orig_params" in config and not isinstance(config["fsdp_use_orig_params"], bool):
        raise ValueError("fsdp_use_orig_params_must_be_boolean")
    if "fsdp_offload_params" in config and not isinstance(config["fsdp_offload_params"], bool):
        raise ValueError("fsdp_offload_params_must_be_boolean")
    return config


def resolve_resume_checkpoint(value, output_dir):
    if value is None:
        return None
    output = Path(output_dir).expanduser()
    if value == "latest":
        from transformers.trainer_utils import get_last_checkpoint
        latest = get_last_checkpoint(str(output))
        if latest is None:
            raise ValueError("no_checkpoint_available_to_resume")
        return latest
    checkpoint = Path(value).expanduser().resolve()
    if not checkpoint.is_dir():
        raise ValueError("resume_checkpoint_directory_missing")
    return str(checkpoint)
