"""Exact dense, Unicode BM25 and score-independent reciprocal rank fusion."""

from collections import defaultdict

import numpy as np
import regex
from rank_bm25 import BM25Okapi

from setu.schemas import clean_text


def tokens(text: str) -> list[str]:
    return regex.findall(r"[\p{L}\p{M}\p{N}]+", clean_text(text).lower())


class LexicalIndex:
    def __init__(self, texts: list[str], ids: list[str]):
        if not texts or len(texts) != len(ids) or len(set(ids)) != len(ids):
            raise ValueError("Nonempty documents and unique matching IDs required")
        self.ids = ids
        self.index = BM25Okapi([tokens(text) for text in texts])

    def search(self, query: str, k: int) -> list[tuple[str, float]]:
        return sorted(
            zip(self.ids, self.index.get_scores(tokens(query)), strict=True),
            key=lambda x: (-x[1], x[0]),
        )[:k]


def lexical_rank(query: str, texts: list[str], ids: list[str], k: int) -> list[tuple[str, float]]:
    return LexicalIndex(texts, ids).search(query, k)


def dense_rank(
    query: np.ndarray, vectors: np.ndarray, ids: list[str], k: int
) -> list[tuple[str, float]]:
    if (
        query.ndim != 1
        or vectors.ndim != 2
        or vectors.shape[1] != len(query)
        or vectors.shape[0] != len(ids)
        or len(set(ids)) != len(ids)
        or k < 1
    ):
        raise ValueError("Embedding dimension/ID mismatch or invalid k")
    if not np.isfinite(query).all() or not np.isfinite(vectors).all():
        raise ValueError("Nonfinite embedding")
    qnorm = np.linalg.norm(query)
    norms = np.linalg.norm(vectors, axis=1)
    if qnorm == 0 or np.any(norms == 0):
        raise ValueError("Zero embedding")
    scores = (vectors @ query) / (norms * qnorm)
    return [
        (id_, float(score))
        for id_, score in sorted(zip(ids, scores, strict=True), key=lambda x: (-x[1], x[0]))[:k]
    ]


def fuse_rankings(
    rankings: list[list[tuple[str, float]]], k: int, constant: int = 60
) -> list[tuple[str, float]]:
    scores: dict[str, float] = defaultdict(float)
    for ranking in rankings:
        for rank, (doc_id, _) in enumerate(dict(ranking).items(), 1):
            scores[doc_id] += 1 / (constant + rank)
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))[:k]
