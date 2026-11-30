"""Bounded MIRACL Hindi evaluation; qrels-derived candidate pool, not official scores."""

import gzip
import hashlib
import json
import os
import random
import time
from collections import defaultdict
from pathlib import Path

import httpx
import numpy as np
from indic_transliteration import sanscript

from setu.artifacts import load_index, save_index
from setu.dimensions import truncate_normalize
from setu.encoders import MODEL_CONFIG, ROOT, Encoder
from setu.metrics import score_ranking
from setu.retrieval import LexicalIndex, dense_rank
from setu.statistics import grouped_interval

TOPICS_REVISION = "5be20db9509754dadad47689368639fcec739c00"
CORPUS_REVISION = "d921ec7e349ce0d28daf30b2da9da5ee698bef0d"
CACHE = ROOT / "artifacts/cache/miracl"


def romanise(text: str) -> str:
    return sanscript.transliterate(text, sanscript.DEVANAGARI, sanscript.ITRANS)


def read_qrels(path: Path) -> tuple[dict[str, set[str]], set[str]]:
    positive = defaultdict(set)
    pool = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        query, _, doc, relevance = line.split()
        pool.add(doc)
        if relevance == "1":
            positive[query].add(doc)
    return dict(positive), pool


def download(url: str, destination: Path):
    if destination.exists():
        return
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".part")
    with httpx.stream("GET", url, follow_redirects=True, timeout=120) as response:
        response.raise_for_status()
        with temporary.open("wb") as stream:
            for chunk in response.iter_bytes(1024 * 1024):
                stream.write(chunk)
    os.replace(temporary, destination)


def run_external(sample_size: int = 100) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    base = f"https://huggingface.co/datasets/miracl/miracl/resolve/{TOPICS_REVISION}/miracl-v1.0-hi"
    download(f"{base}/topics/topics.miracl-v1.0-hi-dev.tsv", CACHE / "topics.tsv")
    download(f"{base}/qrels/qrels.miracl-v1.0-hi-dev.tsv", CACHE / "qrels.tsv")
    positives, pool = read_qrels(CACHE / "qrels.tsv")
    topics = dict(
        line.split("\t", 1)
        for line in (CACHE / "topics.tsv").read_text(encoding="utf-8").splitlines()
    )
    selected = sorted(random.Random(42).sample(sorted(set(topics) & set(positives)), sample_size))
    documents_file = CACHE / "candidate-documents.json"
    if documents_file.exists():
        documents = json.loads(documents_file.read_text(encoding="utf-8"))
    else:
        documents = {}
        for part in [0, 1]:
            path = CACHE / f"docs-{part}.jsonl.gz"
            download(
                f"https://huggingface.co/datasets/miracl/miracl-corpus/resolve/"
                f"{CORPUS_REVISION}/miracl-corpus-v1.0-hi/docs-{part}.jsonl.gz",
                path,
            )
            with gzip.open(path, "rt", encoding="utf-8") as stream:
                for line in stream:
                    doc = json.loads(line)
                    if doc["docid"] in pool:
                        documents[doc["docid"]] = doc
        documents_file.write_text(json.dumps(documents, ensure_ascii=False), encoding="utf-8")
    if not pool <= set(documents):
        raise ValueError("Candidate pool is missing judged documents")
    ids = sorted(documents)
    texts = [documents[id_]["text"] for id_ in ids]
    queries = [
        {
            "id": f"{id_}-{variant}",
            "original_id": id_,
            "variant": variant,
            "text": topics[id_] if variant == "native_hindi" else romanise(topics[id_]),
        }
        for id_ in selected
        for variant in ["native_hindi", "itrans_romanised"]
    ]
    query_ids = [q["id"] for q in queries]
    content_hash = hashlib.sha256(
        json.dumps([texts, queries], ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()
    lexical = LexicalIndex(texts, ids)
    results = {}
    details = []

    def measure(name, ranker, bytes_=0):
        slices = defaultdict(list)
        for query in queries:
            ranked = [id_ for id_, _ in ranker(query)]
            metrics = score_ranking(ranked, positives[query["original_id"]])
            row = {
                "query_id": query["original_id"],
                "variant": query["variant"],
                "method": name,
                **metrics,
            }
            slices[query["variant"]].append(row)
            details.append(row)
        result = {}
        for variant, rows in slices.items():
            result[variant] = {
                metric: float(np.mean([r[metric] for r in rows]))
                for metric in ["recall@5", "mrr@10", "ndcg@10"]
            }
            result[variant]["recall_interval"] = grouped_interval(
                [(row["query_id"], row["recall@5"]) for row in rows]
            )
        results[name] = {"slices": result, "raw_vector_bytes": bytes_}
        print(f"external {name}: {json.dumps(result)}", flush=True)

    measure("bm25", lambda q: lexical.search(q["text"], 10))
    for name in ["e5", "nandi"]:
        config = MODEL_CONFIG[name]
        vectors = []
        encoder = None
        try:
            for label, values, row_ids, kind in [
                ("documents", texts, ids, "document"),
                ("queries", [q["text"] for q in queries], query_ids, "query"),
            ]:
                path = ROOT / f"artifacts/indexes/miracl-{name}-{label}"
                metadata = {
                    "model": name,
                    "revision": config["revision"],
                    "corpus_hash": content_hash,
                    "dimension": config["dimension"],
                    "ids": row_ids,
                    "normalization": "l2",
                    "max_length": 256,
                }
                try:
                    matrix, _ = load_index(path, metadata)
                except (FileNotFoundError, ValueError):
                    if encoder is None:
                        encoder = Encoder(name)
                    matrix = encoder.encode(values, kind)
                    save_index(path, matrix, metadata)
                vectors.append(matrix)
        finally:
            if encoder is not None:
                encoder.close()
        doc_vectors, query_vectors = vectors
        positions = {q["id"]: i for i, q in enumerate(queries)}
        for dimension in [384] if name == "e5" else [768, 512, 256, 128]:
            docs = doc_vectors if name == "e5" else truncate_normalize(doc_vectors, dimension)
            qvectors = (
                query_vectors if name == "e5" else truncate_normalize(query_vectors, dimension)
            )
            measure(
                f"{name}-{dimension}",
                lambda q, d=docs, v=qvectors: dense_rank(v[positions[q["id"]]], d, ids, 10),
                docs.nbytes,
            )
    # Paired deltas retain query identity; no claim that ITRANS is natural Hinglish.
    paired = {}
    for name in results:
        by_variant = {
            variant: {
                r["query_id"]: r["recall@5"]
                for r in details
                if r["method"] == name and r["variant"] == variant
            }
            for variant in ["native_hindi", "itrans_romanised"]
        }
        paired[name] = grouped_interval(
            [
                (id_, by_variant["itrans_romanised"][id_] - by_variant["native_hindi"][id_])
                for id_ in selected
            ]
        )
    report = {
        "dataset": "MIRACL Hindi dev",
        "queries": len(queries),
        "original_queries": len(selected),
        "candidate_documents": len(ids),
        "candidate_protocol": "Union of all judged Hindi dev positives and negatives",
        "topics_revision": TOPICS_REVISION,
        "corpus_revision": CORPUS_REVISION,
        "content_hash": content_hash,
        "query_ids": selected,
        "seed": 42,
        "methods": results,
        "paired_roman_minus_native_recall": paired,
        "created_at_unix": time.time(),
        "models": MODEL_CONFIG,
        "limitations": [
            "Sampled qrels-derived pool, not official full-corpus MIRACL scores",
            "Romanisation is deterministic ITRANS, not human-written Hinglish",
            "No manual verification of transformed queries",
            "E5 was trained on MIRACL training data; other model contamination is unknown",
            "Inputs truncated to 256 tokens; run does not test long-context capability",
        ],
        "sources": [
            "https://huggingface.co/datasets/miracl/miracl",
            "https://huggingface.co/datasets/miracl/miracl-corpus",
        ],
        "license_note": "Hub cards label Apache-2.0; Wikipedia-derived passage attribution"
        " and underlying terms remain relevant. Raw data stays in ignored cache.",
    }
    output = ROOT / "artifacts/reports"
    (output / "external.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    (output / "external-per-query.jsonl").write_text(
        "\n".join(json.dumps(row) for row in details) + "\n", encoding="utf-8"
    )
    return report
