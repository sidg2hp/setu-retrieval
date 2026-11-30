import numpy as np

from setu.benchmark import cached_embeddings
from setu.data import Dataset
from setu.schemas import Document, Query


class ControlledEncoder:
    """Cheap external-encoder boundary: observable output depends on prepared spelling."""

    def __init__(self, name):
        pass

    def encode(self, texts, kind):
        result = np.zeros((len(texts), 384), dtype=np.float32)
        for index, text in enumerate(texts):
            result[index, 0 if "kab" in text else 1] = 1
        return result

    def close(self):
        pass


def test_normalization_change_invalidates_normalized_embedding_cache(tmp_path, monkeypatch):
    import setu.benchmark as benchmark
    from setu.normalization import SPELLINGS

    data = Dataset(
        documents=[
            Document(id="d", family_id="f", title="Refund", body="Refund policy", domain="returns")
        ],
        queries=[
            Query(
                id="q",
                family_id="f",
                text="refund kb",
                variant="noisy",
                split="train",
                relevant_ids=["d"],
            )
        ],
    )
    monkeypatch.setattr(benchmark, "INDEXES", tmp_path)
    monkeypatch.setattr(benchmark, "Encoder", ControlledEncoder)
    before = cached_embeddings(data, "e5")[2]
    assert before[0, 0] == 1
    monkeypatch.setitem(SPELLINGS, "kb", "whenever")
    after = cached_embeddings(data, "e5")[2]
    assert after[0, 1] == 1
