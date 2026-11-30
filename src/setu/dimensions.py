"""Supported Matryoshka prefixes only; truncate both sides and normalize again."""

import numpy as np


def truncate_normalize(vectors: np.ndarray, dimension: int) -> np.ndarray:
    if vectors.ndim != 2 or vectors.shape[1] != 768 or dimension not in {768, 512, 256, 128}:
        raise ValueError("Expected Nandi 768-dimensional vectors and supported prefix size")
    shortened = vectors[:, :dimension].astype(np.float32)
    norms = np.linalg.norm(shortened, axis=1, keepdims=True)
    if np.any(norms == 0) or not np.isfinite(shortened).all():
        raise ValueError("Zero/nonfinite embedding")
    return shortened / norms
