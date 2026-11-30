import numpy as np
import pytest

from setu.artifacts import save_index
from setu.data import load_dataset
from setu.ingestion import document_index_contract, load_serving_index, prepare_indexes


@pytest.mark.parametrize(
    "altered",
    [
        {"model": "adapted"},
        {"adapter_hash": "trained-adapter"},
        {"normalization": "none"},
        {"max_length": 128},
    ],
)
def test_seed_rejects_relabelled_or_incompatible_frozen_index(tmp_path, altered):
    data = load_dataset()
    metadata = {**document_index_contract(data, "e5"), **altered}
    path = tmp_path / "e5-documents"
    save_index(path, np.tile(np.eye(1, 384, dtype=np.float32), (160, 1)), metadata)
    with pytest.raises(ValueError, match="mismatch"):
        load_serving_index(path, data, "e5")


def test_normal_setup_builds_indexes_without_overwriting_published_reports(tmp_path, monkeypatch):
    import setu.ingestion as ingestion

    data = load_dataset()
    monkeypatch.setattr(ingestion, "ROOT", tmp_path)
    reports = tmp_path / "artifacts/reports"
    reports.mkdir(parents=True)
    (reports / "dev.json").write_text("published evidence")
    (reports / "selection.json").write_text("frozen selection")
    for name, dimension in [("e5", 384), ("nandi", 768)]:
        save_index(
            tmp_path / f"artifacts/indexes/{name}-documents",
            np.tile(np.eye(1, dimension, dtype=np.float32), (160, 1)),
            document_index_contract(data, name),
        )
    prepare_indexes(data)
    assert (reports / "dev.json").read_text() == "published evidence"
    assert (reports / "selection.json").read_text() == "frozen selection"
