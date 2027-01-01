# SUSU666 — Universal Knowledge Addressing and Retrieval

**Status: initial local implementation available; advanced retrieval remains in progress.**

SUSU666 is the local-first, domain-general knowledge indexing and retrieval subsystem for HighNode. It is not limited to cooking or programming.

## Scope

Support books, papers, notes, web captures, structured datasets, source code, images, audio transcripts, and video transcripts. Supported formats are added through tested reader adapters.

## Canonical address

A stable logical address identifies where evidence came from:

```text
SUSU666:<DOMAIN>:<TOPIC>:<SOURCE>:<SECTION>:<LOCATION>:<KIND>:<REVISION>
```

Example (illustrative only):

```text
SUSU666:SCI:PHY:BOOK07:CH05:PG142:TEXT:V1
```

Addresses are identifiers, not secrets and not proof that a source is correct. Each record also stores a source checksum, title, language, license/provenance metadata, extraction version, and exact location when available.

## Retrieval pipeline

1. Normalize the query without discarding the user's original wording.
2. Route to one or more candidate domains; allow an unknown/mixed domain.
3. Inspect source metadata and table-of-contents structures.
4. If a reliable index exists, resolve the title to its section/page directly.
5. Otherwise use available ordered headings/page labels to narrow the range. Binary search is valid only when the ordering and comparison predicate are monotonic.
6. Search the narrowed region using lexical retrieval (SQLite FTS5/BM25) and optional compact semantic retrieval.
7. Merge and deduplicate candidates, rerank a small candidate set, and retrieve surrounding context.
8. Verify that the passage actually answers the query; preserve source and location.
9. Return evidence to the reasoner with uncertainty and provenance.

## Search modes

- **DIRECT:** table of contents, bookmarks, structured IDs, exact metadata.
- **HALVE:** binary/range narrowing over reliably ordered headings or page labels.
- **LEXICAL:** token and phrase retrieval using an inverted index.
- **SEMANTIC:** optional local embeddings for paraphrases and related concepts.
- **HYBRID:** combine lexical, semantic, metadata, and structural evidence.
- **MULTI:** search multiple domains for interdisciplinary questions.
- **FALLBACK:** bounded sequential scan or index construction when no trustworthy structure exists.

A midpoint lookup is not automatically a 50% success chance. Binary search halves the candidate range only when the data is ordered and each comparison reliably tells which side contains the target. Unordered or semantically ambiguous material requires a different strategy.

## Format adapters

Initial adapter priorities:
- PDF: outline/bookmarks, page text, page coordinates, OCR fallback.
- EPUB: navigation document, spine, chapter and section anchors.
- DOCX: heading hierarchy, paragraphs, tables.
- HTML/Markdown/TXT: heading tree, anchors, offsets.
- CSV/XLSX: sheets, schema, columns, row filters.
- JSON: key paths and indexed fields.
- Images: OCR and image metadata.
- Audio/video: transcript segments and timestamps; media understanding is a later optional adapter.

Every adapter must preserve source offsets and report extraction errors rather than silently inventing locations.

## Current implementation

The initial Python implementation lives in `supy_ai/knowledge/`:
- `KnowledgeStore` creates a local SQLite catalog and FTS5 full-text index.
- `index_text` and `index_file` split extracted text into overlapping chunks, retain character offsets, compute SHA-256 checksums, and assign SUSU666 addresses.
- `search` performs token-based FTS5/BM25 retrieval and returns source addresses with matching passages.
- `remove` removes a source and its indexed chunks.
- Initial readers support UTF-8 text/Markdown, HTML, DOCX, EPUB spine order, XLSX sheets, and optional PDF extraction through `pypdf`.

This is a first lexical retrieval milestone, not the complete universal pipeline. OCR, audio/video transcription, semantic embeddings, table-of-contents navigation, page-accurate PDF anchors, and binary narrowing are not implemented yet. FTS token matching is not semantic understanding.

## Local storage

Use SQLite for catalog, metadata, and FTS5 indexes; keep large source files outside the database. Indexes are rebuildable caches. Store schema and index versions so upgrades can migrate or rebuild safely.

## Evaluation

Measure recall@k, precision@k, source-location accuracy, index build time, query latency (p50/p95), memory and disk use, and performance by language and file type. Publish test corpus licenses and avoid claiming universal accuracy from a small benchmark.
