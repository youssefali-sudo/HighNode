# HighNode n-1 — partitioned intelligence pipeline

**Status:** engineering design for the native HighNode model path. This document does not claim that the pipeline is already implemented or benchmarked.

## Goals

Keep HighNode n-1 as the only model that generates answers. The surrounding components may prepare, index, protect, and route data, but must not silently substitute a hosted third-party LLM.

## Request path

1. Normalize the incoming text as UTF-8 without losing Arabic diacritics or punctuation.
2. Run a lightweight intent classifier. Initial labels: conversation, retrieval, mathematics, science, coding, writing, and multi-step reasoning. The classifier selects preparation strategies; it does not answer on behalf of the LLM.
3. Segment long inputs into overlapping token windows. Preserve message boundaries, source IDs, offsets, and parent/child relationships. Never split a UTF-8 code point or tokenizer token.
4. Retrieve a bounded set of relevant segments using lexical indexing first; add vector retrieval only after a locally trained embedding model is available and evaluated.
5. Assemble a prompt under the model context budget. Keep the original user question, relevant context, and source references. Deduplicate near-identical segments and rank by relevance.
6. Generate with the local HighNode n-1 checkpoint. If local weights are unavailable, return a clear local-model-not-ready error; do not silently call a remote model.
7. Store optional conversation history using explicit user controls and encrypted-at-rest storage.

## Partitioning and fast access

Use hierarchical segmentation:
- Document level: stable document ID, version, language, provenance, and content hash.
- Section level: headings and semantic boundaries.
- Chunk level: tokenizer-aligned windows with configurable overlap.
- Retrieval level: inverted lexical index mapping terms to chunk IDs, plus metadata filters.

The first implementation should favor a compact inverted index / SQLite FTS5 and bounded top-k retrieval. This is deterministic, inexpensive, and debuggable. Measure retrieval latency and answer quality before adding more complex indexing.

## Question identification

A small local classifier or deterministic baseline can identify broad task families. It should return a label, confidence, and explanation. Low-confidence or mixed requests fall back to a general prompt; never discard the original question. Specialized paths may add tools or context, but the same HighNode n-1 model produces the final answer.

## Tokenization and encoding

Tokenizer output is model input encoding, not encryption. The tokenizer vocabulary size must exactly match the model embedding matrix. Train and freeze the tokenizer before initializing the 1B checkpoint. Keep normalization reversible where practical and test Arabic, Egyptian Arabic, English, numerals, code, and mixed-script text.

## Encryption and integrity

Use SESU444 for encryption of stored private content and authenticated integrity checks. Prefer authenticated encryption (AES-GCM) with unique nonces and managed keys. Do not encrypt token IDs before model inference; decrypt authorized content before tokenization. Keep keys out of the repository, logs, model prompts, and client bundles. Hashes and signatures verify integrity/provenance; they do not replace encryption.

## SUPY language integration

The current HighNode repository contains Python modules under a package named `supy_ai`; that is not proof that the separate SUPY programming language compiler/runtime is integrated. Integrate SUPY only through a documented, tested interface (for example, a small native extension or CLI boundary) after its actual compiler, syntax, and runtime are available. Keep the Python reference implementation as the correctness baseline until parity tests pass. Do not invent SUPY syntax or claim performance gains without benchmarks.

## Required tests and benchmarks

- Arabic/English mixed text round-trip and tokenizer coverage.
- Chunk boundary correctness, overlap, stable IDs, and source offsets.
- Retrieval precision@k / recall@k on a held-out query set.
- Intent-classifier accuracy and low-confidence fallback.
- Prompt budget enforcement and no loss of the original question.
- AES-GCM tamper detection, nonce uniqueness, and key separation.
- End-to-end local inference using a real trained HighNode checkpoint.
- Report p50/p95 latency, throughput, peak memory, and answer-quality metrics separately.

## Non-goals

- This pipeline does not create model intelligence by itself.
- A 1B parameter configuration is not a trained 1B checkpoint.
- No external LLM is used as a hidden fallback.
- No encryption scheme should be presented as a tokenizer or compression algorithm.
