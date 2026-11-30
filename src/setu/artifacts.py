"""Atomic, checksum-verified NumPy artifacts without pickle loading."""

import hashlib
import json
import os
import uuid
from pathlib import Path

import numpy as np


def save_index(path: Path, vectors: np.ndarray, metadata: dict) -> None:
    vectors = np.ascontiguousarray(vectors, dtype=np.float32)
    if (
        vectors.ndim != 2
        or vectors.shape != (len(metadata["ids"]), metadata["dimension"])
        or not np.isfinite(vectors).all()
    ):
        raise ValueError("Index metadata/vector mismatch")
    metadata = {**metadata, "vectors_sha256": hashlib.sha256(vectors.tobytes()).hexdigest()}
    path = path.with_suffix(".npz")
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{uuid.uuid4().hex}.tmp")
    try:
        with temporary.open("wb") as stream:
            np.savez_compressed(
                stream, vectors=vectors, metadata=json.dumps(metadata, sort_keys=True)
            )
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def load_index(path: Path, expected: dict | None = None) -> tuple[np.ndarray, dict]:
    with np.load(path.with_suffix(".npz"), allow_pickle=False) as artifact:
        vectors = artifact["vectors"].copy()
        metadata = json.loads(str(artifact["metadata"]))
    if any(metadata.get(key) != value for key, value in (expected or {}).items()):
        raise ValueError("Model/corpus/dimension metadata mismatch")
    if (
        vectors.shape != (len(metadata["ids"]), metadata["dimension"])
        or not np.isfinite(vectors).all()
        or hashlib.sha256(vectors.tobytes()).hexdigest() != metadata["vectors_sha256"]
    ):
        raise ValueError("Index checksum/shape mismatch")
    return vectors, metadata
