from collections.abc import Sequence

from qdrant_client import QdrantClient

from app.schemas import Passage
from app.vector_search import QdrantVectorRetriever


class FakeEmbedder:
    dimension = 3

    vectors = {
        "refund": [1.0, 0.0, 0.0],
        "password": [0.0, 1.0, 0.0],
        "status": [0.0, 0.0, 1.0],
    }

    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        return [self.vectors[next(key for key in self.vectors if key in text.lower())] for text in texts]


def make_passage(passage_id: str, text: str) -> Passage:
    return Passage(
        passage_id=passage_id,
        document_id=passage_id,
        title=passage_id,
        text=text,
        category="test",
        source="test.md",
        chunk_index=0,
    )


def test_vector_retriever_returns_semantically_nearest_passage() -> None:
    passages = [
        make_passage("refund", "refund policy and money back"),
        make_passage("password", "recover a forgotten password"),
    ]
    retriever = QdrantVectorRetriever(passages, FakeEmbedder(), client=QdrantClient(":memory:"))
    retriever.index()

    results = retriever.search("How do I get a refund?", limit=2)

    assert results[0].passage.passage_id == "refund"
    assert results[0].retrieval_method == "vector"
    assert results[0].rank == 1


def test_vector_retriever_returns_empty_for_blank_query() -> None:
    retriever = QdrantVectorRetriever(
        [make_passage("status", "service status updates")],
        FakeEmbedder(),
        client=QdrantClient(":memory:"),
    )
    retriever.index()
    assert retriever.search(" ") == []
