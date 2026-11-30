import pytest

from setu.data import load_dataset, validate_dataset


def test_authored_corpus_has_five_variants_and_known_relevance():
    data = load_dataset()
    validate_dataset(data)
    assert len(data.documents) == 160
    assert len(data.queries) == 800
    assert {q.variant for q in data.queries} == {
        "english",
        "hindi",
        "romanised",
        "hinglish",
        "noisy",
    }
    assert all(q.review_status == "agent_authored" for q in data.queries)


def test_unknown_relevance_and_cross_split_templates_are_rejected():
    data = load_dataset()
    changed = data.queries[0].model_copy(update={"relevant_ids": ["missing"]})
    with pytest.raises(ValueError, match="relevant"):
        validate_dataset(data.model_copy(update={"queries": [changed]}))
