import numpy as np
import pytest

from setu.artifacts import load_index, save_index


def test_index_roundtrip_rejects_changed_model_corpus_or_dimension(tmp_path):
    metadata = {
        "model": "e5",
        "revision": "abc",
        "corpus_hash": "hash",
        "dimension": 2,
        "ids": ["a", "b"],
        "normalization": "l2",
    }
    save_index(tmp_path / "index", np.eye(2, dtype=np.float32), metadata)
    vectors, loaded = load_index(tmp_path / "index", {"revision": "abc", "dimension": 2})
    assert loaded["ids"] == ["a", "b"]
    assert np.array_equal(vectors, np.eye(2))
    for changed in [{"revision": "wrong"}, {"corpus_hash": "wrong"}, {"dimension": 3}]:
        with pytest.raises(ValueError, match="mismatch"):
            load_index(tmp_path / "index", changed)
    with pytest.raises(ValueError):
        save_index(tmp_path / "bad", np.ones((2, 3)), metadata)
