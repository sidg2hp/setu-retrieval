"""Reproducible, split-explicit retrieval experiments; no generated metric values."""

import hashlib
import json
import subprocess
import time
from collections import defaultdict

import numpy as np

from setu.artifacts import load_index, save_index
from setu.data import Dataset, load_dataset, validate_dataset
from setu.dimensions import truncate_normalize
from setu.encoders import MODEL_CONFIG, ROOT, Encoder, model_config
from setu.metrics import score_ranking
from setu.normalization import normalize_query
from setu.retrieval import LexicalIndex, dense_rank, fuse_rankings
from setu.schemas import Query
from setu.statistics import grouped_interval

REPORTS = ROOT / "artifacts/reports"
INDEXES = ROOT / "artifacts/indexes"


def evaluate_rankings(
    queries: list[Query], rankings: dict[str, list[str]], groups: dict[str, str]
) -> list[dict]:
    rows = []
    for query in queries:
        if query.id not in rankings:
            raise ValueError(f"Missing ranking for {query.id}")
        rows.append(
            {
                "query_id": query.id,
                "query": query.text,
                "variant": query.variant,
                "split": query.split,
                "group": groups[query.family_id],
                "review_status": query.review_status,
                "relevant_ids": query.relevant_ids,
                "ranking": rankings[query.id],
                **score_ranking(rankings[query.id], set(query.relevant_ids)),
            }
        )
    return rows


def summarize(rows: list[dict]) -> dict:
    slices = defaultdict(list)
    for row in rows:
        slices[row["variant"]].append(row)
    result = {}
    for variant, values in sorted(slices.items()):
        result[variant] = {
            metric: float(np.mean([r[metric] for r in values]))
            for metric in ["recall@5", "mrr@10", "ndcg@10"]
        }
        result[variant].update(
            count=len(values),
            recall_interval=grouped_interval([(r["group"], r["recall@5"]) for r in values]),
        )
    return {
        "slices": result,
        "queries": len(rows),
        "macro_recall@5": float(np.mean([v["recall@5"] for v in result.values()])),
    }


def select_method(summaries: dict[str, dict]) -> str:
    return sorted(
        summaries,
        key=lambda method: (
            -summaries[method]["macro_recall@5"],
            -summaries[method]["slices"]["noisy"]["recall@5"],
            method,
        ),
    )[0]


def cached_embeddings(data: Dataset, model: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    config = model_config(model)
    common = {
        "model": model,
        "revision": config["revision"],
        "corpus_hash": data.corpus_hash,
        "dimension": config["dimension"],
        "normalization": "l2",
        "max_length": config["max_length"],
        "adapter_hash": config.get("adapter_hash", ""),
    }
    query_hash = hashlib.sha256(
        json.dumps([q.model_dump() for q in data.queries], sort_keys=True).encode()
    ).hexdigest()
    requests = [
        ("documents", [d.body for d in data.documents], [d.id for d in data.documents], "document"),
        ("queries", [q.text for q in data.queries], [q.id for q in data.queries], "query"),
        (
            "normalized",
            [normalize_query(q.text) for q in data.queries],
            [q.id for q in data.queries],
            "query",
        ),
    ]
    encoder = None
    outputs = []
    try:
        for label, texts, ids, kind in requests:
            metadata = {**common, "ids": ids, "query_hash": query_hash if kind == "query" else ""}
            path = INDEXES / f"{model}-{label}"
            try:
                vectors, _ = load_index(path, metadata)
            except (FileNotFoundError, ValueError):
                if encoder is None:
                    encoder = Encoder(model)
                started = time.perf_counter()
                vectors = encoder.encode(texts, kind)
                save_index(
                    path, vectors, {**metadata, "encode_seconds": time.perf_counter() - started}
                )
            outputs.append(vectors)
    finally:
        if encoder is not None:
            encoder.close()
    return tuple(outputs)


def run_research(split: str = "dev") -> dict:
    if split not in {"dev", "test"}:
        raise ValueError("Experiments must explicitly use dev or test")
    REPORTS.mkdir(parents=True, exist_ok=True)
    selection_file = REPORTS / "selection.json"
    if split == "test" and not selection_file.exists():
        raise ValueError("Freeze development selection before opening test results")
    data = load_dataset()
    validate_dataset(data)
    if split == "test":
        selection = json.loads(selection_file.read_text())
        if selection["corpus_hash"] != data.corpus_hash:
            raise ValueError("Selection corpus mismatch")
    queries = [q for q in data.queries if q.split == split]
    query_positions = {q.id: i for i, q in enumerate(data.queries)}
    groups = {d.family_id: d.template_group or d.family_id for d in data.documents}
    ids = [d.id for d in data.documents]
    lexical = LexicalIndex([d.body for d in data.documents], ids)
    all_rows = []
    summaries = {}

    def measure(method: str, ranker, vector_bytes: int = 0):
        rankings, durations = {}, []
        for query in queries:
            start = time.perf_counter()
            ranking = ranker(query)
            durations.append((time.perf_counter() - start) * 1000)
            rankings[query.id] = [id_ for id_, _ in ranking]
        rows = evaluate_rankings(queries, rankings, groups)
        all_rows.extend({"method": method, **row} for row in rows)
        summary = summarize(rows)
        summary.update(
            raw_vector_bytes=vector_bytes,
            ranking_samples=len(durations),
            ranking_p50_ms=float(np.median(durations)),
            ranking_p95_ms=float(np.quantile(durations, 0.95)),
            timing_scope="cached query vectors + exact ranking; encoder excluded",
        )
        summaries[method] = summary
        print(f"{split} {method}: macro Recall@5={summary['macro_recall@5']:.4f}", flush=True)

    measure("bm25", lambda q: lexical.search(q.text, 10))
    e5docs, e5queries, normalized = cached_embeddings(data, "e5")
    measure(
        "e5", lambda q: dense_rank(e5queries[query_positions[q.id]], e5docs, ids, 10), e5docs.nbytes
    )
    measure(
        "normalized",
        lambda q: dense_rank(normalized[query_positions[q.id]], e5docs, ids, 10),
        e5docs.nbytes,
    )
    measure(
        "hybrid",
        lambda q: fuse_rankings(
            [
                lexical.search(q.text, 20),
                dense_rank(e5queries[query_positions[q.id]], e5docs, ids, 20),
            ],
            10,
        ),
        e5docs.nbytes,
    )
    if (ROOT / "artifacts/models/e5-adapter/adapter_model.safetensors").exists():
        adapted_docs, adapted_queries, _ = cached_embeddings(data, "adapted")
        measure(
            "adapted",
            lambda q: dense_rank(adapted_queries[query_positions[q.id]], adapted_docs, ids, 10),
            adapted_docs.nbytes,
        )
    nandi_docs, nandi_queries, _ = cached_embeddings(data, "nandi")
    for dimension in [768, 512, 256, 128]:
        docs = truncate_normalize(nandi_docs, dimension)
        vectors = truncate_normalize(nandi_queries, dimension)
        measure(
            f"nandi-{dimension}",
            lambda q, d=docs, v=vectors: dense_rank(v[query_positions[q.id]], d, ids, 10),
            docs.nbytes,
        )
    git_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    result = {
        "schema_version": 1,
        "split": split,
        "corpus_hash": data.corpus_hash,
        "git_sha": git_sha,
        "models": MODEL_CONFIG,
        "methods": summaries,
        "documents": len(data.documents),
        "queries": len(queries),
        "synthetic": True,
        "human_reviewed": all(q.review_status == "human_reviewed" for q in queries),
        "cluster_unit": "semantic template (all brands and script variants together)",
        "limitations": [
            "Agent-authored synthetic collection; no human review yet",
            "Repeated fictional-brand policy templates; small candidate pool",
            "Intervals describe sampled templates, not all Hindi speakers",
        ],
    }
    if split == "dev":
        selection = {
            "method": select_method(summaries),
            "corpus_hash": data.corpus_hash,
            "selected_on": "dev",
            "git_sha": git_sha,
            "rule": "macro Recall@5, noisy Recall@5, stable method-name tie-break",
        }
        selection_file.write_text(json.dumps(selection, indent=2), encoding="utf-8")
    (REPORTS / f"{split}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    (REPORTS / f"per-query-{split}.jsonl").write_text(
        "\n".join(json.dumps(row, ensure_ascii=False) for row in all_rows) + "\n", encoding="utf-8"
    )
    return result
