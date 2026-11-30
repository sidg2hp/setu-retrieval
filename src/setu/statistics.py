"""Cluster bootstrap: shared templates and their script variants stay together."""

from collections import defaultdict

import numpy as np


def grouped_interval(rows: list[tuple[str, float]], seed: int = 42, resamples: int = 1000) -> dict:
    groups = defaultdict(list)
    for group, value in rows:
        groups[group].append(value)
    if not groups:
        raise ValueError("Cannot bootstrap an empty evaluation slice")
    values = np.array([np.mean(groups[g]) for g in sorted(groups)])
    rng = np.random.default_rng(seed)
    draws = rng.choice(values, size=(resamples, len(values)), replace=True).mean(axis=1)
    return {
        "mean": float(values.mean()),
        "low": float(np.quantile(draws, 0.025)),
        "high": float(np.quantile(draws, 0.975)),
        "groups": len(values),
        "resamples": resamples,
        "seed": seed,
    }
