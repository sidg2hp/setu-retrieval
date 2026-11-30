import numpy as np
import pytest

from setu.data import load_dataset
from setu.training import contrastive_loss, mine_triples


def test_mining_excludes_held_out_and_all_known_positives():
    data = load_dataset()
    vectors = np.eye(len(data.documents), dtype=np.float32)
    query_vectors = np.zeros((len(data.queries), len(data.documents)), dtype=np.float32)
    query_vectors[:, 0] = 1
    triples = mine_triples(data, vectors, query_vectors)
    train_families = {q.family_id for q in data.queries if q.split == "train"}
    docs = {d.id: d for d in data.documents}
    assert len(triples) > 0
    for triple in triples:
        assert all(docs[id_].family_id in train_families for id_ in triple["negative_ids"])
        assert not set(triple["negative_ids"]) & set(triple["positive_ids"])


def test_contrastive_objective_rewards_true_positive_over_wrong_match():
    import torch

    query = torch.tensor([[1.0, 0.0]])
    positive = torch.tensor([[1.0, 0.0]])
    negative = torch.tensor([[[0.0, 1.0], [-1.0, 0.0]]])
    good = contrastive_loss(query, positive, negative)
    bad = contrastive_loss(
        query, torch.tensor([[0.0, 1.0]]), torch.tensor([[[1.0, 0.0], [-1.0, 0.0]]])
    )
    assert good.item() < bad.item()
    with pytest.raises(ValueError):
        contrastive_loss(query, positive, torch.empty((1, 0, 2)))
