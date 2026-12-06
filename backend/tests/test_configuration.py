from app.service import SearchService
import pytest


def test_default_environment_keeps_ai_models_disabled(monkeypatch) -> None:
    monkeypatch.delenv("ENABLE_AI_MODELS", raising=False)
    service = SearchService.from_environment()
    assert service.vector_retriever is None
    assert service.reranker is None


def test_semantic_startup_reports_cache_guidance(monkeypatch) -> None:
    monkeypatch.setenv("ENABLE_AI_MODELS", "true")
    monkeypatch.setenv("EMBEDDING_MODEL", "missing-embedding-model")
    monkeypatch.setenv("RERANKER_MODEL", "missing-reranker-model")
    with pytest.raises(RuntimeError, match="Semantic models could not start"):
        SearchService.from_environment()
