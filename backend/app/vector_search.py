from collections.abc import Sequence
from typing import Protocol

from qdrant_client import QdrantClient, models

from .schemas import Passage, SearchResult


class Embedder(Protocol):
    @property
    def dimension(self) -> int: ...

    def encode(self, texts: Sequence[str]) -> list[list[float]]: ...


class QdrantVectorRetriever:
    def __init__(
        self,
        passages: list[Passage],
        embedder: Embedder,
        collection_name: str = "documents",
        client: QdrantClient | None = None,
    ) -> None:
        if not passages:
            raise ValueError("At least one passage is required")
        self.passages = {passage.passage_id: passage for passage in passages}
        self.embedder = embedder
        self.collection_name = collection_name
        self.client = client or QdrantClient(":memory:")
        self._ensure_collection()

    def _ensure_collection(self) -> None:
        if not self.client.collection_exists(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                vectors_config=models.VectorParams(size=self.embedder.dimension, distance=models.Distance.COSINE),
            )

    def index(self) -> None:
        vectors = self.embedder.encode([passage.text for passage in self.passages.values()])
        points = [
            models.PointStruct(
                id=index,
                vector=vector,
                payload=passage.model_dump(),
            )
            for index, (passage, vector) in enumerate(zip(self.passages.values(), vectors, strict=True))
        ]
        self.client.upsert(collection_name=self.collection_name, points=points)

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
                passage=self.passages[str(point.payload["passage_id"])],
                score=float(point.score),
                rank=rank,
                retrieval_method="vector",
            )
            for rank, point in enumerate(response.points, start=1)
        ]
