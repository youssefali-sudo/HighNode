"""Train HighNode's byte-level BPE tokenizer from approved local text files."""
import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


SPECIAL_TOKENS = [
    "[PAD]", "[UNK]", "[BOS]", "[EOS]",
    "[SYSTEM]", "[USER]", "[ASSISTANT]",
]
CHAT_TEMPLATE = (
    "{% for message in messages %}"
    "{% if message['role'] == 'system' %}[SYSTEM]\n{{ message['content'] }}\n"
    "{% elif message['role'] == 'user' %}[USER]\n{{ message['content'] }}\n"
    "{% elif message['role'] == 'assistant' %}[ASSISTANT]\n{{ message['content'] }}{{ eos_token }}\n"
    "{% endif %}"
    "{% endfor %}"
    "{% if add_generation_prompt %}[ASSISTANT]\n{% endif %}"
)


def inspect_corpus(paths):
    paths = [Path(path).expanduser() for path in paths]
    manifest = []
    total_bytes = 0
    total_characters = 0
    total_nonempty_lines = 0
    for path in paths:
        digest = hashlib.sha256()
        size = 0
        with path.open("rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(chunk)
                size += len(chunk)
        text = path.read_text(encoding="utf-8")
        nonempty_lines = sum(bool(line.strip()) for line in text.splitlines())
        characters = sum(len(line) for line in text.splitlines() if line.strip())
        if nonempty_lines == 0:
            raise ValueError(f"empty_text_corpus:{path}")
        manifest.append({
            "path": str(path.resolve()),
            "sha256": digest.hexdigest(),
            "bytes": size,
            "nonempty_lines": nonempty_lines,
            "characters": characters,
        })
        total_bytes += size
        total_characters += characters
        total_nonempty_lines += nonempty_lines
    return {
        "files": manifest,
        "total_bytes": total_bytes,
        "total_characters": total_characters,
        "total_nonempty_lines": total_nonempty_lines,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", action="append", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--vocab-size", type=int, default=32000)
    parser.add_argument("--min-frequency", type=int, default=2)
    args = parser.parse_args()
    if args.vocab_size < 256 + len(SPECIAL_TOKENS):
        parser.error(f"vocab-size must be at least {256 + len(SPECIAL_TOKENS)}")
    if args.min_frequency < 1:
        parser.error("min-frequency must be positive")
    paths = [Path(item).expanduser() for item in args.input]
    if any(not path.is_file() for path in paths):
        parser.error("Every input must be an existing local file")
    try:
        corpus = inspect_corpus(paths)
        from tokenizers import Tokenizer, decoders, models, pre_tokenizers, trainers
        from transformers import PreTrainedTokenizerFast
    except (OSError, UnicodeError, ValueError) as exc:
        parser.error(str(exc))
    except ImportError:
        parser.error("Install training extras")

    raw = Tokenizer(models.BPE(unk_token="[UNK]"))
    raw.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    raw.decoder = decoders.ByteLevel()
    trainer = trainers.BpeTrainer(
        vocab_size=args.vocab_size,
        min_frequency=args.min_frequency,
        special_tokens=SPECIAL_TOKENS,
        initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
    )
    raw.train([str(path) for path in paths], trainer)

    tokenizer = PreTrainedTokenizerFast(
        tokenizer_object=raw,
        unk_token="[UNK]",
        pad_token="[PAD]",
        bos_token="[BOS]",
        eos_token="[EOS]",
        additional_special_tokens=["[SYSTEM]", "[USER]", "[ASSISTANT]"],
    )
    tokenizer.chat_template = CHAT_TEMPLATE
    output = Path(args.output).expanduser()
    output.mkdir(parents=True, exist_ok=True)
    tokenizer.save_pretrained(output)

    try:
        import tokenizers
        import transformers
        versions = {
            "tokenizers": tokenizers.__version__,
            "transformers": transformers.__version__,
        }
    except ImportError:
        versions = {}
    metadata = {
        "format_version": 1,
        "project": "HighNode",
        "model_program": "HighNode n-1",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "algorithm": "byte_level_bpe",
        "requested_vocab_size": args.vocab_size,
        "actual_vocab_size": len(tokenizer),
        "minimum_frequency": args.min_frequency,
        "special_tokens": SPECIAL_TOKENS,
        "chat_template": "HighNode role-token template v2 (training-aligned)",
        "corpus": corpus,
        "library_versions": versions,
        "note": "Corpus hashes document inputs but do not establish license or consent.",
    }
    (output / "highnode_tokenizer_run.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({
        "output": str(output),
        "vocab_size": len(tokenizer),
        "corpus_lines": corpus["total_nonempty_lines"],
        "manifest": str(output / "highnode_tokenizer_run.json"),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    raise SystemExit(main())
