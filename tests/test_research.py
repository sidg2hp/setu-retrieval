import numpy as np
import pytest

from setu.dimensions import truncate_normalize
from setu.metrics import score_ranking
from setu.normalization import normalize_query
from setu.retrieval import dense_rank, fuse_rankings, lexical_rank


def test_metrics_use_unique_hits_and_multiple_relevant_documents():
    result = score_ranking(["wrong", "yes", "yes", "other"], {"yes", "other"})
    assert result["recall@5"] == 1
    assert result["mrr@10"] == 0.5
    assert 0 < result["ndcg@10"] < 1
    assert score_ranking([], {"yes"})["mrr@10"] == 0
    assert score_ranking(["yes"] * 8, {"yes", "other"})["recall@5"] == 0.5


def test_lexical_search_handles_hindi_and_roman_text():
    assert (
        lexical_rank(
            "रिफंड", ["रिफंड पांच दिनों में", "पासवर्ड बदलें", "delivery address"], ["a", "b", "c"], 1
        )[0][0]
        == "a"
    )


def test_dense_ranking_ties_are_stable_and_invalid_vectors_rejected():
    assert dense_rank(np.array([1.0, 0.0]), np.array([[1.0, 0.0], [1.0, 0.0]]), ["b", "a"], 2) == [
        ("a", 1.0),
        ("b", 1.0),
    ]
    with pytest.raises(ValueError):
        dense_rank(np.ones(3), np.ones((2, 2)), ["a", "b"], 1)
    with pytest.raises(ValueError):
        dense_rank(np.array([np.nan, 0.0]), np.ones((2, 2)), ["a", "b"], 1)


def test_reciprocal_rank_fusion_uses_ranks_not_incompatible_scores():
    ranks = fuse_rankings([[("a", 100.0), ("b", 1.0)], [("b", 0.9)]], 2)
    assert ranks[0][0] == "b"
    assert ranks[0][1] == pytest.approx(1 / 62 + 1 / 61)


def test_normalization_preserves_negation_numbers_and_english_words():
    assert (
        normalize_query("refund kb milega 500 not paid nahi")
        == "refund kab milega 500 not paid nahi"
    )
    assert normalize_query("पैसा नहीं कटा 500") == "पैसा नहीं कटा 500"


@pytest.mark.parametrize(
    "text",
    ["512 KB से ज़्यादा नहीं", "512 kb से ज़्यादा नहीं", "५१२.५ kb से कम नहीं", "1,024 kB limit", "KB limit"],
)
def test_normalization_preserves_storage_units_in_numeric_context(text):
    assert normalize_query(text) == text


def test_dimension_truncation_renormalizes_and_rejects_bad_input():
    vectors = np.ones((2, 768), dtype=np.float32)
    small = truncate_normalize(vectors, 128)
    assert small.shape == (2, 128)
    assert np.allclose(np.linalg.norm(small, axis=1), 1)
    with pytest.raises(ValueError):
        truncate_normalize(vectors, 384)
    with pytest.raises(ValueError):
        truncate_normalize(np.zeros((2, 768)), 128)
