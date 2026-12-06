from typing import ClassVar

from qdrant_client import QdrantClient

from app.schemas import Passage
from app.vector_search import QdrantVectorRetriever


class FakeEmbedder:
    vectors: ClassVar[dict[str, list[float]]] = {
        "refund": [1.0, 0.0],
        "password": [0.0, 1.0],
    }

    def encode(self, texts: list[str]) -> list[list[float]]:
        return [self.vectors.get(text, [0.5, 0.5]) for text in texts]


def test_qdrant_retriever_returns_semantically_nearest_passage() -> None:
    passages = [
        Passage(document_id="refund", passage_id="refund::chunk-0", title="Refund", text="refund", category="billing", source="test", chunk_index=0),
        Passage(document_id="password", passage_id="password::chunk-0", title="Password", text="password", category="account", source="test", chunk_index=0),
    ]
    retriever = QdrantVectorRetriever(passages, FakeEmbedder(), QdrantClient(":memory:"), "test-documents")

    results = retriever.search("refund", limit=1)

    assert results[0].passage.passage_id == "refund::chunk-0"
    assert results[0].retrieval_method == "vector"


def test_empty_vector_query_returns_no_results() -> None:
    passage = Passage(document_id="one", passage_id="one::chunk-0", title="One", text="refund", category="test", source="test", chunk_index=0)
    retriever = QdrantVectorRetriever([passage], FakeEmbedder(), QdrantClient(":memory:"), "empty-query")
    assert retriever.search(" ") == []
