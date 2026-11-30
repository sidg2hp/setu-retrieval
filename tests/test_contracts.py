import pytest
from pydantic import ValidationError

from setu.schemas import Document, Query, SearchRequest


def test_contracts_reject_blank_and_out_of_bounds_inputs():
    for text in ["", "   ", "\u200b", "a" * 1001]:
        with pytest.raises(ValidationError):
            SearchRequest(query=text)
    for k in [0, 21]:
        with pytest.raises(ValidationError):
            SearchRequest(query="refund", top_k=k)
    assert SearchRequest(query="  मेरा रिफंड?  ").query == "मेरा रिफंड?"


def test_query_variants_are_explicit_and_review_never_defaults_to_human():
    query = Query(
        id="q1",
        family_id="f1",
        text="refund?",
        variant="english",
        split="train",
        relevant_ids=["d1"],
    )
    assert query.review_status == "agent_authored"
    with pytest.raises(ValidationError):
        Query(**{**query.model_dump(), "variant": "unknown"})
    with pytest.raises(ValidationError):
        Query(**{**query.model_dump(), "relevant_ids": []})
    with pytest.raises(ValidationError):
        Document(id="d1", family_id="f1", title="Refund", body=" ", domain="returns")
