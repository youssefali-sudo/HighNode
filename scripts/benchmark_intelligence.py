"""Measure HighNode's lightweight planner and SUSU666 retrieval latency.

This is a reproducible microbenchmark, not a model-quality or end-to-end
inference benchmark. Run with: python scripts/benchmark_intelligence.py
"""
from __future__ import annotations

import argparse
import json
import math
import statistics
import tempfile
import time
from pathlib import Path

from supy_ai.intelligence import plan_request
from supy_ai.knowledge import KnowledgeStore


QUERIES = (
    "كيف تعمل الشبكات العصبية؟",
    "translate this paragraph",
    "calculate invoice tax",
    "اشرح الطاقة والحركة",
    "find information about SQLite indexing",
)

DOCUMENT_TEMPLATE = (
    "HighNode SUSU666 local knowledge retrieval uses SQLite FTS5 and BM25. "
    "Arabic search supports الشبكات العصبية والطاقة والحركة. "
    "Developer tools index source files and retrieve bounded relevant passages. "
    "Intent planning routes coding mathematics science writing and retrieval requests. "
)


def percentile(samples: list[float], value: float) -> float:
    ordered = sorted(samples)
    if not ordered:
        return 0.0
    index = max(0, min(len(ordered) - 1, math.ceil(value * len(ordered)) - 1))
    return ordered[index]


def summarize(samples: list[float]) -> dict[str, float]:
    return {
        "iterations": len(samples),
        "p50_ms": round(statistics.median(samples), 4),
        "p95_ms": round(percentile(samples, 0.95), 4),
        "mean_ms": round(statistics.fmean(samples), 4),
    }


def run(documents: int, iterations: int) -> dict[str, object]:
    planner_samples: list[float] = []
    retrieval_samples: list[float] = []

    with tempfile.TemporaryDirectory(prefix="highnode-benchmark-") as directory:
        store = KnowledgeStore(Path(directory) / "benchmark.sqlite3")
        for index in range(documents):
            text = (DOCUMENT_TEMPLATE + f" Document identifier {index}.") * 5
            store.index_text(
                text,
                title=f"synthetic-document-{index:05d}",
                source_name=f"synthetic/{index:05d}.txt",
                source_id=f"benchmark:{index:05d}",
                language="mixed",
            )

        for index in range(iterations):
            query = QUERIES[index % len(QUERIES)]

            started = time.perf_counter()
            plan_request(query)
            planner_samples.append((time.perf_counter() - started) * 1000)

            started = time.perf_counter()
            store.search(query, limit=5)
            retrieval_samples.append((time.perf_counter() - started) * 1000)

    return {
        "benchmark": "HighNode planner + SUSU666 FTS5 retrieval",
        "scope": "synthetic local microbenchmark; excludes model inference and network",
        "documents_indexed": documents,
        "iterations_per_stage": iterations,
        "planner": summarize(planner_samples),
        "retrieval": summarize(retrieval_samples),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--documents", type=int, default=100)
    parser.add_argument("--iterations", type=int, default=200)
    args = parser.parse_args()
    if args.documents < 1 or args.iterations < 1:
        parser.error("--documents and --iterations must be positive")
    print(json.dumps(run(args.documents, args.iterations), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
