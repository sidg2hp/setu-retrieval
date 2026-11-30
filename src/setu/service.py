"""Live search orchestration. Inference is serialized and model swaps are explicit."""

import os
import threading
import time
import uuid

from setu.dimensions import truncate_normalize
from setu.encoders import MODEL_CONFIG, Encoder
from setu.normalization import normalize_query
from setu.retrieval import LexicalIndex, fuse_rankings
from setu.schemas import Hit, SearchRequest, SearchResponse


class BusyError(Exception):
    pass


class UnavailableError(Exception):
    pass


class SearchService:
    def __init__(self, store):
        self.store = store
        self.lock = threading.Lock()
        self.encoder = None
        self.lexical = {}

    def methods(self):
        active = self.store.active()
        available = ["bm25"] if active else []
        if "e5" in active:
            available += ["e5", "hybrid", "normalized"]
        if "nandi" in active:
            available += ["nandi"]
        return {
            "available": available,
            "active_indexes": active,
            "processing_mode": os.environ.get("SETU_PROCESSING_MODE", "local"),
        }

    def search(self, request: SearchRequest, request_id: str | None = None):
        if not self.lock.acquire(blocking=False):
            raise BusyError("Another search is running. Try again shortly.")
        started = time.perf_counter()
        try:
            methods = self.methods()
            if request.method not in methods["available"]:
                raise UnavailableError("This method has no complete active index.")
            name = "nandi" if request.method == "nandi" else "e5"
            active = methods["active_indexes"]
            version = active.get(name) or next(iter(active.values()))
            corpus = request.corpus_version or version["corpus_id"]
            if request.method != "bm25" and corpus != version["corpus_id"]:
                raise UnavailableError("Requested corpus differs from this method's active index.")
            docs = self.store.documents(corpus)
            if not docs:
                raise UnavailableError("Requested corpus has no searchable passages.")
            if corpus not in self.lexical:
                self.lexical[corpus] = LexicalIndex(
                    [d["body"] for d in docs], [d["id"] for d in docs]
                )
            lexical = self.lexical[corpus]
            if request.method == "bm25":
                ranking = lexical.search(request.query, request.top_k)
                model_version = "bm25-unicode-v1"
            else:
                config = MODEL_CONFIG[name]
                if version["revision"] != config["revision"]:
                    raise UnavailableError("Active model revision differs from the pinned encoder.")
                if self.encoder is None or self.encoder.name != name:
                    if self.encoder is not None:
                        self.encoder.close()
                        self.encoder = None
                    device = os.environ.get("SETU_DEVICE", "auto")
                    self.encoder = Encoder(name, None if device == "auto" else device)
                text = (
                    normalize_query(request.query)
                    if request.method == "normalized"
                    else request.query
                )
                vector = self.encoder.encode([text], "query")
                if name == "nandi":
                    vector = truncate_normalize(vector, version["dimension"])
                ranking = self.store.dense_search(
                    version["model_id"],
                    corpus,
                    vector[0].tolist(),
                    20 if request.method == "hybrid" else request.top_k,
                )
                if request.method == "hybrid":
                    ranking = fuse_rankings([lexical.search(text, 20), ranking], request.top_k)
                model_version = version["model_id"]
            by_id = {d["id"]: d for d in docs}
            hits = [
                Hit(
                    **{
                        key: by_id[id_][key]
                        for key in ["id", "title", "body", "domain", "source_label"]
                    },
                    score=score,
                    rank=rank,
                )
                for rank, (id_, score) in enumerate(ranking, 1)
            ]
            return SearchResponse(
                hits=hits,
                method=request.method,
                elapsed_ms=(time.perf_counter() - started) * 1000,
                corpus_version=corpus,
                model_version=model_version,
                request_id=request_id or uuid.uuid4().hex,
                processing_mode=methods["processing_mode"],
            )
        finally:
            self.lock.release()
