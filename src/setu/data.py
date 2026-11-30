"""Load and validate the versioned, explicitly synthetic evaluation collection."""

import hashlib
import json
from pathlib import Path

import regex
from pydantic import BaseModel

from setu.encoders import ROOT
from setu.normalization import normalize_query
from setu.schemas import Document, Query
from setu.splits import validate_splits


class Dataset(BaseModel):
    documents: list[Document]
    queries: list[Query]

    @property
    def corpus_hash(self) -> str:
        payload = [d.model_dump() for d in sorted(self.documents, key=lambda x: x.id)]
        return hashlib.sha256(
            json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()
        ).hexdigest()


def load_dataset(path: Path | None = None) -> Dataset:
    path = path or ROOT / "data"
    documents = [
        Document.model_validate_json(line)
        for line in (path / "documents.jsonl").read_text(encoding="utf-8").splitlines()
        if line
    ]
    queries = []
    for file in sorted(path.glob("queries-*.jsonl")):
        queries.extend(
            Query.model_validate_json(line)
            for line in file.read_text(encoding="utf-8").splitlines()
            if line
        )
    return Dataset(documents=documents, queries=queries)


def validate_dataset(dataset: Dataset) -> None:
    docs = {d.id: d for d in dataset.documents}
    if len(docs) != len(dataset.documents):
        raise ValueError("Duplicate document IDs")
    if len({q.id for q in dataset.queries}) != len(dataset.queries):
        raise ValueError("Duplicate query IDs")
    rows = []
    families = []
    canonical_queries = []
    for query in dataset.queries:
        if not query.text.strip():
            raise ValueError("Blank query")
        families.append((query.family_id, query.split))
        canonical = " ".join(
            regex.findall(r"[\p{L}\p{M}\p{N}]+", normalize_query(query.text).casefold())
        )
        canonical_queries.append((canonical, query.split))
        for doc_id in query.relevant_ids:
            if doc_id not in docs:
                raise ValueError(f"Unknown relevant document {doc_id}")
            if docs[doc_id].family_id != query.family_id:
                raise ValueError("Relevance belongs to another policy family")
            rows.append((docs[doc_id].template_group or docs[doc_id].family_id, query.split))
    validate_splits(rows)
    validate_splits(families)
    validate_splits(canonical_queries)
