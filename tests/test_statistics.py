import pytest

from setu.statistics import grouped_interval


def test_grouped_interval_is_deterministic_and_keeps_shared_template_together():
    rows = [("a", 1.0), ("a", 1.0), ("b", 0.0), ("b", 0.0)]
    first = grouped_interval(rows, seed=42)
    assert first == grouped_interval(rows, seed=42)
    assert first["mean"] == 0.5
    assert first["low"] == 0
    assert first["high"] == 1
    assert first["groups"] == 2
    with pytest.raises(ValueError):
        grouped_interval([])
