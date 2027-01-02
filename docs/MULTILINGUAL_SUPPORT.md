# HighNode multilingual support

HighNode is being engineered as a Unicode-first, language-extensible system.

## What this layer provides now

- NFC canonical normalization without stripping diacritics, Arabic tatweel, or joiner characters.
- Mixed-script profiling for common writing systems, including Arabic, Hebrew, Latin, Cyrillic, Greek, Indic scripts, Southeast Asian scripts, Japanese, Chinese, Korean, Ethiopic, Armenian, Georgian, and others.
- Right-to-left and left-to-right hints for mixed-direction text.
- Extensible BCP-47-like language tags rather than a hard-coded allowlist.

## Important boundaries

A writing-system hint is not language identification. For example, Latin script is used by many unrelated languages. This layer does not yet provide reliable identification for every language, translation, speech recognition, or model fluency. The model's actual quality in a language depends on tokenizer coverage, representative licensed training data, compute, and per-language evaluation.

## Roadmap

1. Add tokenizer coverage reports by Unicode block and language.
2. Build a licensed, balanced corpus with language and domain metadata.
3. Add script-aware and language-aware evaluation sets, including low-resource languages.
4. Measure quality separately for each language and publish gaps.
5. Add RTL/LTR UI and API tests for mixed-script input.
6. Expand model training only when data provenance and compute are verified.

Never interpret an unrecognized script as invalid text; preserve it and route it through the general Unicode path.
