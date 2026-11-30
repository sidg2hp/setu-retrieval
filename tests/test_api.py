import pytest
from fastapi.testclient import TestClient

from setu.api import create_app


class UnavailableStore:
    def active(self):
        raise ConnectionError("database unavailable")

    def evaluations(self):
        raise ConnectionError("database unavailable")


def test_liveness_is_separate_from_readiness_and_database_error_is_redacted():
    with TestClient(create_app(store=UnavailableStore())) as client:
        assert client.get("/health/live").status_code == 200
        response = client.get("/health/ready")
        assert response.status_code == 503
        assert "request_id" in response.json()
        assert "password" not in response.text.lower()


@pytest.mark.parametrize(
    "payload",
    [
        {"query": " "},
        {"query": "x" * 1001},
        {"query": "refund", "top_k": 21},
        {"query": "refund", "top_k": True},
        {"query": "refund", "method": "imaginary"},
    ],
)
def test_invalid_requests_are_rejected_without_inference(payload):
    with TestClient(create_app(store=UnavailableStore())) as client:
        assert client.post("/api/v1/search", json=payload).status_code == 422


def test_query_text_is_not_reflected_in_validation_errors():
    secret = "sensitive-" + "x" * 1001
    with TestClient(create_app(store=UnavailableStore())) as client:
        response = client.post("/api/v1/search", json={"query": secret})
        assert "sensitive-" not in response.text


def test_public_api_has_no_write_or_remote_fetch_routes():
    with TestClient(create_app(store=UnavailableStore())) as client:
        assert client.post("/api/v1/ingest", json={"url": "http://example.com"}).status_code == 404
        assert client.post("/api/v1/search", content=b"x" * 20000).status_code == 413
