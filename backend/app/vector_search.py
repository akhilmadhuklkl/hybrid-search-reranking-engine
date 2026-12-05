from collections.abc import Sequence
from typing import Protocol

from qdrant_client import QdrantClient, models

from .schemas import Passage, SearchResult


class Embedder(Protocol):
    def encode(self, texts: Sequence[str]) -> list[list[float]]: ...


class SentenceTransformerEmbedder:
    """Production embedder backed by a Sentence Transformers model."""

    def __init__(self, model_name: str = "sentence-transformers/all-MiniLM-L6-v2", device: str = "cpu") -> None:
        from sentence_transformers import SentenceTransformer

        self.model = SentenceTransformer(model_name, device=device)

    def encode(self, texts: Sequence[str]) -> list[list[float]]:
        vectors = self.model.encode(list(texts), normalize_embeddings=True)
        return vectors.tolist()


class QdrantVectorRetriever:
    def __init__(
        self,
        passages: list[Passage],
        embedder: Embedder,
        client: QdrantClient,
        collection_name: str = "documents",
    ) -> None:
        if not passages:
            raise ValueError("At least one passage is required")
        self.passages = {passage.passage_id: passage for passage in passages}
        self.embedder = embedder
        self.client = client
        self.collection_name = collection_name
        self._ensure_collection()
        self._index(passages)

    def reindex(self, passages: list[Passage]) -> None:
        if not passages:
            raise ValueError("At least one passage is required")
        self.passages = {passage.passage_id: passage for passage in passages}
        self.client.delete_collection(self.collection_name)
        self._ensure_collection()
        self._index(passages)

    def _ensure_collection(self) -> None:
        if not self.client.collection_exists(self.collection_name):
            dimension = len(self.embedder.encode(["dimension probe"])[0])
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(size=dimension, distance=models.Distance.COSINE),
            )

    def _index(self, passages: list[Passage]) -> None:
        vectors = self.embedder.encode([passage.text for passage in passages])
        self.client.upsert(
            collection_name=self.collection_name,
            points=[
                models.PointStruct(
                    id=index,
                    vector=vector,
                    payload=passage.model_dump(),
                )
                for index, (passage, vector) in enumerate(zip(passages, vectors, strict=True))
            ],
        )

    def search(self, query: str, limit: int = 5) -> list[SearchResult]:
        if not query.strip():
            return []
        if limit < 1:
            raise ValueError("limit must be positive")
        query_vector = self.embedder.encode([query])[0]
        response = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=limit,
            with_payload=True,
        )
        return [
            SearchResult(
                passage=Passage.model_validate(point.payload),
                score=float(point.score),
                rank=rank,
                retrieval_method="vector",
            )
            for rank, point in enumerate(response.points, start=1)
        ]
