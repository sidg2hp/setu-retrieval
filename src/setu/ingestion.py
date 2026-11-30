"""One preprocessing contract for builders and serving ingestion."""

import hashlib
import json
import time
from pathlib import Path

import numpy as np

from setu.artifacts import load_index, save_index
from setu.data import Dataset, load_dataset, validate_dataset
from setu.encoders import ROOT, Encoder, model_config, retrieval_texts


def prepared_text_hash(texts: list[str], model: str, kind: str) -> str:
    prepared = {"role": kind, "texts": retrieval_texts(texts, model, kind)}
    return hashlib.sha256(
        json.dumps(prepared, ensure_ascii=False, sort_keys=True).encode()
    ).hexdigest()


def document_index_contract(data: Dataset, model: str) -> dict:
    config = model_config(model)
    return {
        "model": model,
        "revision": config["revision"],
        "corpus_hash": data.corpus_hash,
        "dimension": config["dimension"],
        "normalization": "l2",
        "max_length": config["max_length"],
        "adapter_hash": config.get("adapter_hash", ""),
        "ids": [d.id for d in data.documents],
        "query_hash": "",
        "prepared_text_hash": prepared_text_hash(
            [d.body for d in data.documents], model, "document"
        ),
    }


def load_serving_index(path: Path, data: Dataset, model: str) -> tuple[np.ndarray, dict]:
    return load_index(path, document_index_contract(data, model))


def prepare_indexes(data: Dataset | None = None) -> dict:
    """Build serving vectors only; never overwrite research reports or selection."""
    data = data if data is not None else load_dataset()
    validate_dataset(data)
    result = {}
    for name in ["e5", "nandi"]:
        path = ROOT / f"artifacts/indexes/{name}-documents"
        contract = document_index_contract(data, name)
        try:
            vectors, _ = load_serving_index(path, data, name)
        except (FileNotFoundError, ValueError):
            encoder = Encoder(name)
            try:
                started = time.perf_counter()
                vectors = encoder.encode([d.body for d in data.documents], "document")
                save_index(
                    path, vectors, {**contract, "encode_seconds": time.perf_counter() - started}
                )
            finally:
                encoder.close()
        result[name] = {"documents": len(vectors), "dimension": vectors.shape[1]}
    return result
