# HighNode n-1 multilingual corpus intake plan

## Purpose

Define a reproducible, auditable path from approved source material to HighNode n-1 training data. This document is a gate, not evidence that a corpus has already been collected or approved.

## Supported initial coverage

Build balanced, separately measurable subsets for:

- Modern Standard Arabic.
- Egyptian Arabic, with dialect labels only where confidently known.
- English.
- Mathematics and science explanations.
- Programming examples with expected outputs or tests.
- General instruction-following and multi-turn dialogue.

Do not infer a speaker's identity, age, location, or other sensitive traits from text. Preserve only task-relevant language and domain labels.

## Source approval

Every source must have a provenance record containing its exact URL or origin, acquisition date, author/publisher where available, exact license identifier, license text or evidence, attribution requirements, permitted modifications, and reviewer decision.

Accept material only after human review confirms that the license and source terms permit the intended use. CC0/public-domain material may be considered after verifying the public-domain claim and jurisdiction. CC-BY material requires retained attribution and license notices. Share-alike, non-commercial, no-derivatives, custom, unclear, or conflicting terms must be held for explicit review rather than silently treated as approved. A schema-valid license string is not proof of permission.

Do not ingest scraped websites, books, forums, private messages, school records, or user conversations merely because they are publicly reachable or technically downloadable. Do not ingest personal or sensitive data without a documented lawful basis, appropriate consent, and privacy review. Exclude secrets, credentials, private identifiers, and unnecessary personal information.

## Record format and quality

Use the JSONL message schema in ../data/schema.json. Each conversation must carry source, exact license, language, and a reviewed category. Keep provenance evidence outside the public training examples where it contains sensitive acquisition or contact details.

Before approval:

1. Validate JSONL structure and required metadata.
2. Normalize Unicode carefully without changing meaning or Arabic orthography.
3. Detect exact and near duplicates before assigning splits.
4. Group related examples, translations, and paraphrases into one split.
5. Remove benchmark/test answers and known evaluation material from training.
6. Review factual claims, answer correctness, code safety, and language quality.
7. Label MSA, Egyptian Arabic, English, mixed-language, and unknown separately.
8. Sample manually by source, language, domain, and split.
9. Record rejected items and reasons without retaining unnecessary personal text.

## Split and leakage controls

Create train/validation/test partitions by source group or conversation family, not by individual message. Keep all translations, rewrites, and near-duplicates of an item in the same partition. Build tokenizer vocabulary from the training partition only. Freeze the test partition and its hashes before model selection. Use validation data for iteration; evaluate the test set only for final reports.

## Release manifest

Every training run should record:

- Dataset version and SHA-256 hashes for each split.
- Source IDs, exact licenses, attribution notices, and approval status.
- Counts by language, domain, source, and split.
- Deduplication and filtering tool versions and configuration.
- Tokenizer revision and training-data hash.
- Model config, random seed, optimizer, objective, and training command.
- Evaluation results by language and category, plus known limitations.

Do not publish raw source records when their license, privacy status, or terms do not permit redistribution. Publish a sanitized manifest and attribution file where appropriate.

## Promotion gate

A corpus is not training-ready until provenance, legal/terms review, privacy, quality, deduplication, split isolation, and human sampling all pass. A pipeline success or a non-empty dataset is not an approval decision.
