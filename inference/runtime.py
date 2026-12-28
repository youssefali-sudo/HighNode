"""Local-only checkpoint runtime; no remote fallback or generated-code execution."""
import math
from pathlib import Path
from threading import RLock


def validate_chat_messages(messages):
    if not isinstance(messages, list) or not 1 <= len(messages) <= 64:
        raise ValueError("messages_must_contain_1_to_64_items")
    allowed = {"system", "user", "assistant"}
    total_chars = 0
    seen_non_system = False
    previous_role = None
    for index, message in enumerate(messages):
        if not isinstance(message, dict) or set(message) != {"role", "content"}:
            raise ValueError(f"invalid_message_shape:{index}")
        role, content = message["role"], message["content"]
        if role not in allowed:
            raise ValueError(f"invalid_message_role:{index}")
        if not isinstance(content, str) or not content.strip():
            raise ValueError(f"invalid_message_content:{index}")
        total_chars += len(content)
        if total_chars > 30000:
            raise ValueError("conversation_too_long")
        if role == "system":
            if seen_non_system or index != 0:
                raise ValueError("system_message_must_be_first")
        else:
            seen_non_system = True
            if role == previous_role:
                raise ValueError(f"conversation_roles_must_alternate")
            previous_role = role
    if messages[-1]["role"] != "user":
        raise ValueError("last_message_must_be_user")


def format_chat_prompt(messages, tokenizer):
    validate_chat_messages(messages)
    if getattr(tokenizer, "chat_template", None):
        return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
    markers = {"system": "[SYSTEM]", "user": "[USER]", "assistant": "[ASSISTANT]"}
    return "".join(f"{markers[item['role']]}\n{item['content']}\n" for item in messages) + "[ASSISTANT]\n"


def validate_generation_request(prompt, max_new_tokens, temperature, top_p):
    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("prompt_must_be_nonempty")
    if not isinstance(max_new_tokens, int) or isinstance(max_new_tokens, bool) or not 1 <= max_new_tokens <= 2048:
        raise ValueError("max_new_tokens_out_of_range")
    if not isinstance(temperature, (int, float)) or isinstance(temperature, bool) or not math.isfinite(temperature) or not 0 <= temperature <= 2:
        raise ValueError("temperature_out_of_range")
    if not isinstance(top_p, (int, float)) or isinstance(top_p, bool) or not math.isfinite(top_p) or not 0 < top_p <= 1:
        raise ValueError("top_p_out_of_range")


class LocalModelRuntime:
    def __init__(self, checkpoint, device="auto"):
        self.checkpoint = Path(checkpoint).expanduser()
        self.device = device
        self._model = None
        self._tokenizer = None
        self._lock = RLock()
        self._resolved_device = None

    @property
    def loaded(self):
        with self._lock:
            return self._model is not None and self._tokenizer is not None

    @property
    def resolved_device(self):
        return self._resolved_device

    def load(self):
        with self._lock:
            if self._model is not None and self._tokenizer is not None:
                return
            if not self.checkpoint.is_dir():
                raise FileNotFoundError(f"Local checkpoint missing: {self.checkpoint}")
            try:
                import torch
                from transformers import AutoModelForCausalLM, AutoTokenizer
            except ImportError as exc:
                raise RuntimeError("Install inference extras") from exc
            target_device = self.device
            if target_device == "auto":
                target_device = "cuda" if torch.cuda.is_available() else "cpu"
            if target_device.startswith("cuda") and not torch.cuda.is_available():
                raise RuntimeError("cuda_requested_but_unavailable")
            tokenizer = AutoTokenizer.from_pretrained(
                str(self.checkpoint), local_files_only=True, trust_remote_code=False
            )
            model = AutoModelForCausalLM.from_pretrained(
                str(self.checkpoint),
                local_files_only=True,
                trust_remote_code=False,
                torch_dtype="auto",
                device_map={"": target_device},
            )
            model.eval()
            self._tokenizer = tokenizer
            self._model = model
            self._resolved_device = target_device

    def generate_messages(self, messages, max_new_tokens=256, temperature=0.7, top_p=0.9):
        validate_chat_messages(messages)
        with self._lock:
            if self._model is None or self._tokenizer is None:
                raise RuntimeError("model_not_loaded")
            prompt = format_chat_prompt(messages, self._tokenizer)
        return self.generate(prompt, max_new_tokens, temperature, top_p, add_special_tokens=False)

    def generate(self, prompt, max_new_tokens=256, temperature=0.7, top_p=0.9, add_special_tokens=True):
        validate_generation_request(prompt, max_new_tokens, temperature, top_p)
        with self._lock:
            if self._model is None or self._tokenizer is None:
                raise RuntimeError("model_not_loaded")
            try:
                import torch
            except ImportError as exc:
                raise RuntimeError("Install inference extras") from exc
            inputs = self._tokenizer(prompt, return_tensors="pt", add_special_tokens=add_special_tokens)
            input_length = inputs["input_ids"].shape[1]
            context_limit = getattr(self._model.config, "max_position_embeddings", None)
            if isinstance(context_limit, int) and context_limit > 0 and input_length + max_new_tokens > context_limit:
                raise ValueError("context_window_exceeded")
            device = next(self._model.parameters()).device
            # Some decoder-only architectures do not accept token_type_ids.
            # Keep only model inputs required for causal language generation.
            inputs = {
                key: value.to(device)
                for key, value in inputs.items()
                if key in {"input_ids", "attention_mask"}
            }
            generation_args = {**inputs, "max_new_tokens": max_new_tokens, "do_sample": temperature > 0}
            if temperature > 0:
                generation_args["temperature"] = temperature
                generation_args["top_p"] = top_p
            pad_token_id = self._tokenizer.pad_token_id
            if pad_token_id is None:
                pad_token_id = self._tokenizer.eos_token_id
            if pad_token_id is not None:
                generation_args["pad_token_id"] = pad_token_id
            if self._tokenizer.eos_token_id is not None:
                generation_args["eos_token_id"] = self._tokenizer.eos_token_id
            with torch.inference_mode():
                output = self._model.generate(**generation_args)
            return self._tokenizer.decode(output[0][input_length:], skip_special_tokens=True)
