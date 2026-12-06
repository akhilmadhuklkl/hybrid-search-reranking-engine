from app.schemas import Document, Passage
from app.document_store import JsonDocumentStore
from app.service import SearchService
from app.service import create_qdrant_client


class FakeVectorRetriever:
    def reindex(self, passages):
        self.reindexed = passages

    def search(self, query: str, limit: int):
        return []


class FakeReranker:
    def predict(self, pairs):
        return [1.0 for _ in pairs]


def test_qdrant_client_supports_in_memory_configuration() -> None:
    client = create_qdrant_client(":memory:")
    assert client.collection_exists("missing") is False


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


def test_indexing_refreshes_both_keyword_and_vector_indexes() -> None:
    vector = FakeVectorRetriever()
    service = SearchService([Passage(document_id="one", passage_id="one::chunk-0", title="One", text="old", category="test", source="test", chunk_index=0)], vector_retriever=vector)
    service.index_documents([Document(document_id="two", title="Two", text="new", category="test", source="test")])
    assert {passage.document_id for passage in vector.reindexed} == {"one", "two"}


def test_indexing_replaces_existing_document_id_without_duplicates() -> None:
    service = SearchService([Passage(document_id="one", passage_id="one::chunk-0", title="One", text="old", category="test", source="test", chunk_index=0)])
    service.index_documents([Document(document_id="one", title="One updated", text="new content", category="test", source="updated.md")])
    assert len(service.passages) == 1
    assert service.passages[0].title == "One updated"
    assert service.search("new content", "bm25", 1)[0].passage.document_id == "one"


def test_service_reloads_persisted_documents_on_startup(tmp_path) -> None:
    store = JsonDocumentStore(str(tmp_path / "documents.json"))
    document = Document(document_id="persisted", title="Persisted guide", text="restart persistence phrase", category="test", source="persisted.md")
    store.upsert([document])
    service = SearchService(document_store=store)
    assert service.search("restart persistence phrase", "bm25", 1)[0].passage.document_id == "persisted"
