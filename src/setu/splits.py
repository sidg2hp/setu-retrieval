"""Stable splits at semantic template-group level, never at query level."""

import hashlib
from collections.abc import Iterable


def split_family(group_id: str) -> str:
    bucket = int(hashlib.sha256(group_id.encode()).hexdigest()[:8], 16) % 100
    return "train" if bucket < 60 else "dev" if bucket < 80 else "test"


def validate_splits(rows: Iterable[tuple[str, str]]) -> None:
    observed: dict[str, str] = {}
    for group, split in rows:
        if group in observed and observed[group] != split:
            raise ValueError(f"Split leakage in group {group}")
        observed[group] = split
