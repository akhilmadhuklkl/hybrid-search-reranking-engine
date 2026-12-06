from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert set(response.json()) == {"status", "service", "version"}
    assert response.json()["status"] == "ok"
    assert response.json()["service"] == "hybrid-search-api"
    assert response.json()["version"] == "0.1.0"


def test_root_endpoint_returns_service_message() -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert set(response.json()) == {"message"}
    assert response.json()["message"] == "Hybrid Search + Reranking Engine API"


def test_capabilities_report_default_search_modes() -> None:
    response = client.get("/capabilities")
    assert response.status_code == 200
    assert response.json()["bm25"] is True
    assert set(response.json()) == {"bm25", "vector", "hybrid", "reranked"}


def test_capabilities_endpoint_reports_bm25_availability() -> None:
    response = client.get("/capabilities")
    assert response.status_code == 200
    assert response.json()["bm25"] is True
    assert response.json()["vector"] is False


def test_stats_endpoint_reports_indexed_content() -> None:
    response = client.get("/stats")
    assert response.status_code == 200
    assert set(response.json()) == {"documents", "passages"}
    assert response.json()["documents"] > 0
    assert response.json()["passages"] > 0


def test_documents_endpoint_lists_indexed_metadata() -> None:
    response = client.get("/documents")
    assert response.status_code == 200
    assert response.json()["documents"][0]["document_id"]
    assert set(response.json()["documents"][0]) == {"document_id", "title", "category", "source"}
    document_ids = [item["document_id"] for item in response.json()["documents"]]
    assert document_ids == sorted(document_ids)


def test_document_detail_endpoint_returns_full_document() -> None:
    response = client.get("/documents/support-002")
    assert response.status_code == 200
    assert set(response.json()) == {"document_id", "title", "text", "category", "source"}
    assert response.json()["document_id"] == "support-002"


def test_document_detail_endpoint_returns_not_found() -> None:
    response = client.get("/documents/missing-document")
    assert response.status_code == 404


def test_document_delete_endpoint_removes_document() -> None:
    document = {"document_id": "delete-me", "title": "Delete guide", "text": "temporary deletion phrase", "category": "test", "source": "delete.md"}
    assert client.post("/documents/index", json={"documents": [document]}).status_code == 200
    response = client.delete("/documents/delete-me")
    assert response.status_code == 200
    assert response.json()["document_id"] == "delete-me"
    assert response.json()["deleted"] is True
    assert response.json()["total_documents"] > 0
    assert response.json()["total_passages"] > 0
    assert all(item["document_id"] != "delete-me" for item in client.get("/documents").json()["documents"])


def test_document_delete_endpoint_returns_not_found() -> None:
    response = client.delete("/documents/missing-document")
    assert response.status_code == 404


def test_responses_include_process_timing() -> None:
    response = client.get("/health")
    assert response.headers["X-Process-Time-Ms"]


def test_local_frontend_origin_is_allowed() -> None:
    response = client.get("/health", headers={"Origin": "http://localhost:3000"})
    assert response.headers["access-control-allow-origin"] == "http://localhost:3000"


def test_loopback_frontend_origin_is_allowed() -> None:
    response = client.get("/health", headers={"Origin": "http://127.0.0.1:3000"})
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:3000"


def test_search_endpoint_returns_bm25_results() -> None:
    response = client.post("/search", json={"query": "payment error P-104", "mode": "bm25", "limit": 3})
    assert response.status_code == 200
    assert response.json()["results"][0]["passage"]["document_id"] == "support-002"
    assert response.json()["latency_ms"] >= 0
    assert response.headers["X-Process-Time-Ms"]


def test_search_endpoint_trims_valid_query_whitespace() -> None:
    response = client.post("/search", json={"query": "  payment error P-104  ", "mode": "bm25", "limit": 3})
    assert response.status_code == 200
    assert response.json()["query"] == "payment error P-104"


def test_search_endpoint_rejects_empty_query() -> None:
    response = client.post("/search", json={"query": "", "mode": "bm25"})
    assert response.status_code == 422


def test_search_endpoint_rejects_whitespace_only_query() -> None:
    response = client.post("/search", json={"query": "   ", "mode": "bm25"})
    assert response.status_code == 422


def test_search_endpoint_rejects_unknown_mode() -> None:
    response = client.post("/search", json={"query": "refund", "mode": "keyword"})
    assert response.status_code == 422


def test_search_endpoint_rejects_invalid_limit() -> None:
    response = client.post("/search", json={"query": "refund", "mode": "bm25", "limit": 0})
    assert response.status_code == 422
    upper_response = client.post("/search", json={"query": "refund", "mode": "bm25", "limit": 51})
    assert upper_response.status_code == 422


def test_search_endpoint_accepts_limit_boundaries() -> None:
    lower_response = client.post("/search", json={"query": "refund", "mode": "bm25", "limit": 1})
    upper_response = client.post("/search", json={"query": "refund", "mode": "bm25", "limit": 50})
    assert lower_response.status_code == 200
    assert upper_response.status_code == 200


def test_unavailable_mode_is_explicit() -> None:
    response = client.post("/search", json={"query": "refund", "mode": "vector"})
    assert response.status_code == 501


def test_evaluation_endpoint_rejects_unknown_mode() -> None:
    response = client.post("/evaluation/run", json={"mode": "keyword", "limit": 5})
    assert response.status_code == 422


def test_evaluation_endpoint_rejects_invalid_limit() -> None:
    response = client.post("/evaluation/run", json={"mode": "bm25", "limit": 0})
    assert response.status_code == 422


def test_comparison_endpoint_rejects_unknown_mode() -> None:
    response = client.post("/evaluation/compare", json={"mode": "keyword", "limit": 5})
    assert response.status_code == 422


def test_comparison_endpoint_rejects_invalid_limit() -> None:
    response = client.post("/evaluation/compare", json={"mode": "bm25", "limit": 0})
    assert response.status_code == 422


def test_document_indexing_rebuilds_searchable_passages() -> None:
    response = client.post(
        "/documents/index",
        json={"documents": [{"document_id": "new-1", "title": "New guide", "text": "A unique indexing phrase", "category": "guide", "source": "new.md"}]},
    )
    assert response.status_code == 200
    assert response.json()["documents_indexed"] == 1
    assert response.json()["passages_indexed"] == 1
    assert response.json()["total_documents"] > 1
    assert response.json()["total_passages"] > 1

    search_response = client.post("/search", json={"query": "unique indexing phrase", "mode": "bm25"})
    assert search_response.json()["results"][0]["passage"]["document_id"] == "new-1"
    retained_response = client.post("/search", json={"query": "payment error P-104", "mode": "bm25"})
    assert retained_response.status_code == 200
    assert retained_response.json()["results"][0]["passage"]["document_id"] == "support-002"


def test_document_indexing_rejects_empty_document_list() -> None:
    response = client.post("/documents/index", json={"documents": []})
    assert response.status_code == 422


def test_document_indexing_rejects_incomplete_document() -> None:
    response = client.post("/documents/index", json={"documents": [{"document_id": "incomplete", "title": "Missing text"}]})
    assert response.status_code == 422


def test_document_indexing_rejects_blank_required_fields() -> None:
    response = client.post(
        "/documents/index",
        json={"documents": [{"document_id": "   ", "title": "Guide", "text": "Useful text", "category": "guide", "source": "guide.md"}]},
    )
    assert response.status_code == 422


def test_document_indexing_rejects_oversized_fields() -> None:
    document = {"document_id": "d" * 201, "title": "Guide", "text": "Useful text", "category": "guide", "source": "guide.md"}
    response = client.post("/documents/index", json={"documents": [document]})
    assert response.status_code == 422

    document["document_id"] = "valid-id"
    document["text"] = "x" * 100_001
    response = client.post("/documents/index", json={"documents": [document]})
    assert response.status_code == 422


def test_document_indexing_trims_required_fields() -> None:
    response = client.post(
        "/documents/index",
        json={"documents": [{"document_id": " trimmed-doc ", "title": " Guide ", "text": " Useful text ", "category": " guide ", "source": " guide.md "}]},
    )
    assert response.status_code == 200
    listed = client.get("/documents").json()["documents"]
    document = next(item for item in listed if item["document_id"] == "trimmed-doc")
    assert document["title"] == "Guide"


def test_document_indexing_updates_existing_document_id() -> None:
    first = {"document_id": "replace-me", "title": "Old guide", "text": "legacy phrase", "category": "guide", "source": "old.md"}
    second = {"document_id": "replace-me", "title": "New guide", "text": "replacement phrase", "category": "guide", "source": "new.md"}
    assert client.post("/documents/index", json={"documents": [first]}).status_code == 200
    response = client.post("/documents/index", json={"documents": [second]})
    assert response.status_code == 200
    assert response.json()["total_documents"] > 0
    new_search = client.post("/search", json={"query": "replacement phrase", "mode": "bm25"})
    old_search = client.post("/search", json={"query": "legacy phrase", "mode": "bm25"})
    assert new_search.json()["results"][0]["passage"]["title"] == "New guide"
    assert all("legacy phrase" not in result["passage"]["text"] for result in old_search.json()["results"] if result["passage"]["document_id"] == "replace-me")


def test_evaluation_endpoint_returns_metrics() -> None:
    response = client.post("/evaluation/run", json={"mode": "bm25", "limit": 5})
    assert response.status_code == 200
    body = response.json()
    assert body["query_count"] == 6
    assert 0 <= body["recall_at_k"] <= 1
    assert "p95_latency_ms" in body


def test_evaluation_compare_returns_available_modes() -> None:
    response = client.post("/evaluation/compare", json={"limit": 5})
    assert response.status_code == 200
    assert [item["mode"] for item in response.json()["results"]] == ["bm25"]
