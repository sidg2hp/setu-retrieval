"""Validated boundaries for authored data and live search."""

import unicodedata
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

Variant = Literal["english", "hindi", "romanised", "hinglish", "noisy"]
Split = Literal["train", "dev", "test"]
Method = Literal["bm25", "e5", "hybrid", "normalized", "nandi", "adapted"]


def clean_text(value: str) -> str:
    return " ".join(unicodedata.normalize("NFC", value).replace("\u200b", "").split())


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Document(StrictModel):
    id: str = Field(min_length=1)
    family_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    body: str = Field(min_length=1)
    domain: str = Field(min_length=1)
    template_group: str = ""
    source_label: str = "Original fictional Setu policy; agent authored"

    @field_validator("id", "family_id", "title", "body", "domain", mode="before")
    @classmethod
    def normalize(cls, value: str) -> str:
        return clean_text(value)


class Query(StrictModel):
    id: str = Field(min_length=1)
    family_id: str = Field(min_length=1)
    text: str = Field(min_length=1)
    variant: Variant
    split: Split
    relevant_ids: list[str] = Field(min_length=1)
    review_status: Literal["agent_authored", "human_reviewed"] = "agent_authored"
    provenance: str = "agent_authored"


class SearchRequest(StrictModel):
    query: str = Field(min_length=1, max_length=1000)
    method: Method = "hybrid"
    top_k: int = Field(default=5, ge=1, le=20, strict=True)
    corpus_version: str | None = Field(default=None, pattern=r"^[0-9a-f]{64}$")

    @field_validator("query", mode="before")
    @classmethod
    def normalize(cls, value: str) -> str:
        if not isinstance(value, str):
            raise ValueError("Query must be text")
        if len(value) > 1000:
            raise ValueError("Query exceeds 1000 characters")
        return clean_text(value)


class Hit(StrictModel):
    id: str
    title: str
    body: str
    domain: str
    source_label: str
    score: float
    rank: int


class SearchResponse(StrictModel):
    hits: list[Hit]
    method: str
    elapsed_ms: float
    corpus_version: str
    model_version: str
    request_id: str
    processing_mode: str = "local"
