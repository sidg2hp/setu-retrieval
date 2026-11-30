import pytest

from setu.benchmark import evaluate_rankings, select_method
from setu.schemas import Query


def test_evaluation_keeps_variant_and_template_provenance():
    query = Query(
        id="q", family_id="f", text="refund", variant="hindi", split="dev", relevant_ids=["right"]
    )
    rows = evaluate_rankings([query], {"q": ["wrong", "right"]}, {"f": "template"})
    assert rows[0]["mrr@10"] == 0.5
    assert rows[0]["group"] == "template"
    assert rows[0]["review_status"] == "agent_authored"
    with pytest.raises(ValueError, match="Missing"):
        evaluate_rankings([query], {}, {"f": "template"})


def test_method_selection_uses_development_macro_slices():
    summaries = {
        "bm25": {"macro_recall@5": 0.5, "slices": {"noisy": {"recall@5": 0.4}}},
        "e5": {"macro_recall@5": 0.8, "slices": {"noisy": {"recall@5": 0.7}}},
    }
    assert select_method(summaries) == "e5"
