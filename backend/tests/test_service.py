from app.schemas import Passage
from app.service import SearchService


class FakeVectorRetriever:
    def search(self, query: str, limit: int):
        return []


class FakeReranker:
    def predict(self, pairs):
        return [1.0 for _ in pairs]


def test_service_supports_vector_and_hybrid_modes_with_injected_retrievers() -> None:
    passage = Passage(document_id="one", passage_id="one::chunk-0", title="One", text="refund policy", category="billing", source="test", chunk_index=0)

    class VectorRetriever:
        def search(self, query: str, limit: int):
            from app.schemas import SearchResult
            return [SearchResult(passage=passage, score=0.9, rank=1, retrieval_method="vector")]

    service = SearchService([passage], vector_retriever=VectorRetriever(), reranker=FakeReranker())
    assert service.search("refund", "vector", 1)[0].retrieval_method == "vector"
    assert service.search("refund", "hybrid", 1)[0].retrieval_method.startswith("hybrid:")
    assert service.search("refund", "reranked", 1)[0].retrieval_method == "reranker"
