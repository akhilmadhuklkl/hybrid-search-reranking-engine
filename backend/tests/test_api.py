from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_search_endpoint_returns_bm25_results() -> None:
    response = client.post("/search", json={"query": "payment error P-104", "mode": "bm25", "limit": 3})
    assert response.status_code == 200
    assert response.json()["results"][0]["passage"]["document_id"] == "support-002"


def test_search_endpoint_rejects_empty_query() -> None:
    response = client.post("/search", json={"query": "", "mode": "bm25"})
    assert response.status_code == 422


def test_unavailable_mode_is_explicit() -> None:
    response = client.post("/search", json={"query": "refund", "mode": "vector"})
    assert response.status_code == 501
