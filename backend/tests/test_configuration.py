from app.service import SearchService


def test_default_environment_keeps_ai_models_disabled(monkeypatch) -> None:
    monkeypatch.delenv("ENABLE_AI_MODELS", raising=False)
    service = SearchService.from_environment()
    assert service.vector_retriever is None
    assert service.reranker is None
