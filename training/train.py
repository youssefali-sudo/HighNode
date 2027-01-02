"""Reproducible local causal-LM training; never downloads model or dataset inputs.

HighNode CPU seed training uses this same verified entry point.
"""
import argparse
import hashlib
import inspect
import json
import platform
from datetime import datetime, timezone
from pathlib import Path


def sha256_file(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def check_jsonl(path, expected_split=None):
    from supy_ai.data.validate import validate_file
    count, failures = validate_file(path)
    if count == 0:
        raise ValueError(f"empty_dataset:{path}")
    if failures:
        raise ValueError(f"invalid_dataset:{path}:{failures[:3]}")
    if expected_split:
        with Path(path).open(encoding="utf-8") as stream:
            for line_number, line in enumerate(stream, 1):
                row = json.loads(line)
                declared = row.get("split")
                if declared is not None and declared != expected_split:
                    raise ValueError(
                        f"wrong_split:{path}:{line_number}:expected_{expected_split}:got_{declared}"
                    )
    return count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model", required=True)
    parser.add_argument("--tokenizer", required=True)
    train_input = parser.add_mutually_exclusive_group(required=True)
    train_input.add_argument("--train-file")
    train_input.add_argument("--shard-manifest", help="Verified training shard manifest produced by training/shard_jsonl.py")
    parser.add_argument("--validation-file")
    parser.add_argument("--output", required=True)
    parser.add_argument("--epochs", type=float, default=1)
    parser.add_argument("--streaming", action="store_true", help="Stream JSONL records and tokenize on demand without materializing the full tokenized dataset")
    parser.add_argument("--max-steps", type=int, help="Required with --streaming; bounds the streaming training run")
    parser.add_argument("--batch-size", type=int, default=1)
    parser.add_argument("--gradient-accumulation-steps", type=int, default=1)
    parser.add_argument("--max-length", type=int, default=1024)
    parser.add_argument("--learning-rate", type=float, default=5e-5)
    parser.add_argument("--weight-decay", type=float, default=0.01)
    parser.add_argument("--warmup-ratio", type=float, default=0.03)
    parser.add_argument("--lr-scheduler-type", choices=("linear", "cosine", "cosine_with_restarts"), default="cosine")
    parser.add_argument("--max-grad-norm", type=float, default=1.0)
    parser.add_argument("--bf16", action="store_true", help="Use CUDA bfloat16 mixed precision")
    parser.add_argument("--fp16", action="store_true", help="Use CUDA float16 mixed precision")
    parser.add_argument("--gradient-checkpointing", action="store_true", help="Trade compute for lower activation memory")
    parser.add_argument("--fsdp", choices=("full_shard", "shard_grad_op", "hybrid_shard"))
    parser.add_argument("--fsdp-config", help="Local JSON file with Hugging Face FSDP options")
    parser.add_argument("--resume-from-checkpoint", help="Checkpoint directory or 'latest' to resume optimizer and scheduler state")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--assistant-only-loss", action="store_true", help="Train loss only on assistant response tokens")
    args = parser.parse_args()
    from training.streaming import validate_streaming_options
    try:
        validate_streaming_options(
            streaming=args.streaming,
            max_steps=args.max_steps,
            resume_from_checkpoint=args.resume_from_checkpoint,
        )
    except ValueError as exc:
        parser.error(str(exc))

    for name in ("model", "tokenizer"):
        if not Path(getattr(args, name)).exists():
            parser.error(f"Local path missing: {getattr(args, name)}")
    if args.train_file and not Path(args.train_file).is_file():
        parser.error(f"Training file missing: {args.train_file}")
    if args.validation_file and not Path(args.validation_file).is_file():
        parser.error(f"Validation file missing: {args.validation_file}")
    from training.distributed import load_fsdp_config, resolve_resume_checkpoint
    try:
        if args.fsdp_config and not args.fsdp:
            raise ValueError("--fsdp-config requires --fsdp")
        fsdp_config = load_fsdp_config(args.fsdp_config)
    except (OSError, ValueError) as exc:
        parser.error(f"Invalid FSDP config: {exc}")
    if args.fsdp and int(__import__("os").environ.get("WORLD_SIZE", "1")) < 2:
        parser.error("FSDP requires a multi-process torchrun launch; use scripts/launch_distributed_training.sh")
    if (args.epochs <= 0 or args.batch_size < 1 or
            args.gradient_accumulation_steps < 1 or args.max_length < 8 or
            args.learning_rate <= 0 or args.weight_decay < 0 or
            not 0 <= args.warmup_ratio < 1 or args.max_grad_norm <= 0 or
            (args.bf16 and args.fp16)):
        parser.error("Invalid training parameters")

    shard_info = None
    try:
        if args.shard_manifest:
            from training.shards import load_shard_manifest
            shard_info = load_shard_manifest(args.shard_manifest, expected_split="train")
            train_files = shard_info["paths"]
            train_count = shard_info["records"]
        else:
            train_files = [args.train_file]
            train_count = check_jsonl(args.train_file, "train")
        validation_count = (
            check_jsonl(args.validation_file, "validation")
            if args.validation_file else 0
        )
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    try:
        import torch
        import transformers
        from datasets import load_dataset
        from transformers import (
            AutoModelForCausalLM, AutoTokenizer,
            DataCollatorForLanguageModeling, Trainer, TrainerCallback,
            TrainingArguments, set_seed,
        )
    except ImportError:
        parser.error("Install training extras")

    if args.bf16 or args.fp16:
        if not torch.cuda.is_available():
            parser.error("Mixed precision flags require a CUDA GPU")
        if args.bf16 and not torch.cuda.is_bf16_supported():
            parser.error("This CUDA GPU does not support bfloat16")

    set_seed(args.seed)
    tokenizer = AutoTokenizer.from_pretrained(args.tokenizer, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(args.model, local_files_only=True)
    if model.get_input_embeddings().num_embeddings != len(tokenizer):
        parser.error(
            "Tokenizer vocabulary size must match model embeddings; "
            "rebuild model with tokenizer vocab size"
        )

    data_files = {"train": train_files}
    if args.validation_file:
        data_files["validation"] = args.validation_file
    dataset = load_dataset("json", data_files=data_files, streaming=args.streaming)

    from training.assistant_mask import (
        build_chat_example, assistant_token_labels, summarize_supervised_targets
    )

    def render(row):
        return build_chat_example(row["messages"], tokenizer.eos_token or "")

    def tokenize(row):
        encoded = tokenizer(
            row["text"],
            truncation=True,
            max_length=args.max_length,
        )
        if args.assistant_only_loss:
            offsets = tokenizer(
                row["text"],
                truncation=True,
                max_length=args.max_length,
                return_offsets_mapping=True,
            )["offset_mapping"]
            encoded["labels"] = assistant_token_labels(
                encoded["input_ids"], offsets, row["assistant_spans"]
            )
        return encoded

    train_dataset = dataset["train"].map(render)
    train_dataset = train_dataset.map(tokenize, remove_columns=train_dataset.column_names)
    target_coverage = None
    if args.assistant_only_loss:
        target_coverage = {"train": summarize_supervised_targets(train_dataset)}
    eval_dataset = None
    if args.validation_file:
        eval_dataset = dataset["validation"].map(render)
        eval_dataset = eval_dataset.map(tokenize, remove_columns=eval_dataset.column_names)
        if args.assistant_only_loss:
            target_coverage["validation"] = summarize_supervised_targets(eval_dataset)

    from training.token_accounting import count_dataset_tokens
    # Do not exhaust a streaming dataset before the actual training run merely
    # to produce an inventory count. Actual consumed tokens are counted below.
    token_accounting = None if args.streaming else {
        "train": count_dataset_tokens(train_dataset, "train"),
    }
    if eval_dataset is not None and token_accounting is not None:
        token_accounting["validation"] = count_dataset_tokens(eval_dataset, "validation")

    strategy_key = (
        "eval_strategy"
        if "eval_strategy" in inspect.signature(TrainingArguments).parameters
        else "evaluation_strategy"
    )
    training_options = {
        "output_dir": args.output,
        "num_train_epochs": args.epochs,
        "max_steps": args.max_steps if args.max_steps is not None else -1,
        "per_device_train_batch_size": args.batch_size,
        "gradient_accumulation_steps": args.gradient_accumulation_steps,
        "learning_rate": args.learning_rate,
        "weight_decay": args.weight_decay,
        "warmup_ratio": args.warmup_ratio,
        "lr_scheduler_type": args.lr_scheduler_type,
        "max_grad_norm": args.max_grad_norm,
        "bf16": args.bf16,
        "fp16": args.fp16,
        "gradient_checkpointing": args.gradient_checkpointing,
        "seed": args.seed,
        "ddp_find_unused_parameters": False,
        "data_seed": args.seed,
        "save_strategy": "steps" if args.streaming else "epoch",
        "save_total_limit": 2,
        "load_best_model_at_end": eval_dataset is not None,
        "logging_steps": 10,
        "report_to": [],
    }
    training_options[strategy_key] = (
        "steps" if args.streaming else "epoch"
    ) if eval_dataset is not None else "no"
    if args.streaming:
        # Keep evaluation and checkpoint cadence bounded and aligned for
        # load_best_model_at_end. The final train step is evaluated below too.
        cadence = max(1, min(500, args.max_steps))
        training_options["save_steps"] = cadence
        if eval_dataset is not None:
            training_options["eval_steps"] = cadence
    if args.fsdp:
        training_options["fsdp"] = [args.fsdp]
        if fsdp_config is not None:
            training_options["fsdp_config"] = fsdp_config
    training_args = TrainingArguments(**training_options)
    if args.gradient_checkpointing:
        model.config.use_cache = False
    if args.assistant_only_loss:
        from transformers import DataCollatorForSeq2Seq
        collator = DataCollatorForSeq2Seq(
            tokenizer=tokenizer,
            model=model,
            padding=True,
            label_pad_token_id=-100,
        )
    else:
        collator = DataCollatorForLanguageModeling(tokenizer=tokenizer, mlm=False)
    from training.run_accounting import TrainingTokenCounter

    token_counter = TrainingTokenCounter()

    class AccountingTrainer(Trainer):
        def training_step(self, model, inputs, num_items_in_batch=None):
            token_counter.record(dict(inputs))
            parent_step = super().training_step
            if "num_items_in_batch" in inspect.signature(parent_step).parameters:
                return parent_step(model, inputs, num_items_in_batch)
            return parent_step(model, inputs)

    trainer = AccountingTrainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        data_collator=collator,
    )
    try:
        resume_checkpoint = resolve_resume_checkpoint(args.resume_from_checkpoint, args.output)
        from training.token_ledger import (
            combine_totals, empty_totals, load_ledger, write_ledger,
        )
        prior_ledger = load_ledger(resume_checkpoint) if resume_checkpoint else None
    except (OSError, ValueError) as exc:
        parser.error(f"Invalid resume token ledger: {exc}")
    prior_totals = prior_ledger["totals"] if prior_ledger else empty_totals()

    class TokenLedgerCallback(TrainerCallback):
        def on_save(self, callback_args, state, control, **kwargs):
            # Callback runs on each distributed worker; all-reduce before rank-zero write.
            # distributed_totals returns exactly the ledger schema fields.
            invocation = token_counter.distributed_totals(torch)
            cumulative = combine_totals(prior_totals, invocation)
            if state.is_world_process_zero:
                checkpoint_dir = Path(callback_args.output_dir) / f"checkpoint-{state.global_step}"
                write_ledger(checkpoint_dir, state.global_step, cumulative)
            return control

    trainer.add_callback(TokenLedgerCallback())
    train_result = trainer.train(resume_from_checkpoint=resume_checkpoint)
    final_eval_metrics = trainer.evaluate() if eval_dataset is not None else {}
    actual_training_tokens = token_counter.distributed_totals(torch)
    cumulative_training_tokens = combine_totals(prior_totals, actual_training_tokens)
    if trainer.is_world_process_zero():
        write_ledger(args.output, trainer.state.global_step, cumulative_training_tokens)
    trainer.model.config.use_cache = True
    trainer.save_model(args.output)
    if trainer.is_world_process_zero():
        tokenizer.save_pretrained(args.output)

    output = Path(args.output)
    if not trainer.is_world_process_zero():
        return 0
    output.mkdir(parents=True, exist_ok=True)
    from training.checkpoint_integrity import discover_weight_files
    try:
        checkpoint_weight_files = discover_weight_files(output)
    except (OSError, ValueError):
        # Keep the training manifest honest; the standalone verifier will reject
        # a run whose weight inventory could not be established.
        checkpoint_weight_files = []
    metadata = {
        "format_version": 1,
        "project": "HighNode",
        "model_program": "HighNode n-1",
        "device": "cuda" if torch.cuda.is_available() else "cpu",
        "cuda_device": (torch.cuda.get_device_name(0) if torch.cuda.is_available() else None),
        "cuda_device_count": torch.cuda.device_count() if torch.cuda.is_available() else 0,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "seed": args.seed,
        "python": platform.python_version(),
        "torch": torch.__version__,
        "transformers": transformers.__version__,
        "model_source": str(Path(args.model).resolve()),
        "tokenizer_source": str(Path(args.tokenizer).resolve()),
        "train_file": str(Path(args.train_file).resolve()) if args.train_file else None,
        "train_sha256": sha256_file(args.train_file) if args.train_file else None,
        "shard_manifest": str(Path(args.shard_manifest).resolve()) if args.shard_manifest else None,
        "shard_manifest_sha256": shard_info["manifest_sha256"] if shard_info else None,
        "train_shard_count": len(shard_info["paths"]) if shard_info else 1,
        "train_records": train_count,
        "dataset_token_inventory": token_accounting,
        "actual_training_token_accounting": actual_training_tokens,
        "cumulative_training_token_accounting": cumulative_training_tokens,
        "checkpoint_weight_files": checkpoint_weight_files,
        "prior_checkpoint_ledger_loaded": prior_ledger is not None,
        "token_accounting_note": (
            "Invocation counts cover this training invocation. Cumulative counts "
            "include a prior checkpoint only when its validated ledger was present; "
            "legacy checkpoints without a ledger start a new verified accounting chain."
        ),
        "validation_file": str(Path(args.validation_file).resolve()) if args.validation_file else None,
        "validation_sha256": sha256_file(args.validation_file) if args.validation_file else None,
        "validation_records": validation_count,
        "epochs": args.epochs,
        "streaming": args.streaming,
        "max_steps": args.max_steps,
        "batch_size": args.batch_size,
        "gradient_accumulation_steps": args.gradient_accumulation_steps,
        "max_length": args.max_length,
        "learning_rate": args.learning_rate,
        "weight_decay": args.weight_decay,
        "bf16": args.bf16,
        "fp16": args.fp16,
        "gradient_checkpointing": args.gradient_checkpointing,
        "fsdp": args.fsdp,
        "fsdp_config": fsdp_config,
        "resume_from_checkpoint": resume_checkpoint,
        "world_size": int(__import__("os").environ.get("WORLD_SIZE", "1")),
        "assistant_only_loss": args.assistant_only_loss,
        "assistant_target_coverage": target_coverage,
        "train_metrics": train_result.metrics,
        "final_eval_metrics": final_eval_metrics,
        "status": "trained_from_random_initialization",
        "note": "Training completion only confirms an optimization run and saved checkpoint. Capability claims require held-out evaluation on representative, independently reviewed data.",
    }
    (output / "highnode_training_run.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print("Training finished. Inspect the run manifest and evaluate before release.")


if __name__ == "__main__":
    raise SystemExit(main())
