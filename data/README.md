# HighNode dataset governance

Training inputs are local JSONL files conforming to [schema.json](schema.json).
Every record must include a source and an exact license identifier. The validator
checks structure; it does not establish ownership, permission, or legal suitability.

## Reproducible preparation

Install the project and run the preparation utility with an explicit allow-list:

```bash
python scripts/validate_dataset.py --input path/to/source.jsonl
python scripts/prepare_dataset.py \
  --input path/to/source.jsonl \
  --output-dir build/dataset \
  --approved-license CC0
```

Repeat `--input` and `--approved-license` for additional files and licenses.
Only local files are read. Records with an unapproved license, invalid schema,
or malformed JSON stop the run. Exact duplicate conversations are removed
using a stable content hash; a stable hash bucket assigns train/validation/test
splits so duplicate conversations cannot cross splits.

The output contains `train.jsonl`, `validation.jsonl`, `test.jsonl` and
`manifest.json`. The manifest records counts and declared provenance labels,
not raw conversation text. Keep source URLs, acquisition records, consent and
license evidence in a separately access-controlled provenance register.

The split proportions are approximate (90/5/5), especially for small corpora.
This is exact-duplicate prevention, not semantic deduplication or a guarantee
against benchmark contamination. Review data quality, privacy, consent and
license compatibility before training.


## Quality profiling

After validation and preparation, inspect a local split without uploading its
contents:

```bash
python -m supy_ai.data.quality --input build/dataset/train.jsonl --output build/dataset/quality-train.json
python -m supy_ai.data.quality --input build/dataset/validation.jsonl --output build/dataset/quality-validation.json
```

The report summarizes declared language, source, license, category, conversation
length, exact duplicates, and a coarse Unicode script profile. The script profile
is only a heuristic (Arabic/Latin/mixed/other), not language identification.
It cannot verify factual correctness, permission, consent, or suitability.
Human review and provenance approval remain mandatory.
