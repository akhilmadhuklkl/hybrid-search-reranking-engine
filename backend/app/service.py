import json
from pathlib import Path

from .ingestion import chunk_documents
from .hybrid_search import reciprocal_rank_fusion
from .reranking import rerank
from .retrieval import BM25Retriever
from .schemas import Document, SearchResult


class SearchService:
    def __init__(self, passages=None, vector_retriever=None, reranker=None) -> None:
        if passages is None:
            documents_path = Path(__file__).parents[2] / "data" / "raw" / "documents.json"
            documents = [Document.model_validate(item) for item in json.loads(documents_path.read_text(encoding="utf-8"))]
            passages = chunk_documents(documents)
        self.passages = passages
        self.bm25 = BM25Retriever(passages)
        self.vector_retriever = vector_retriever
        self.reranker = reranker

    def index_documents(self, documents: list[Document]) -> tuple[int, int]:
        passages = chunk_documents(documents)
        self.passages = passages
        self.bm25 = BM25Retriever(passages)
        return len(documents), len(passages)

    def search(self, query: str, mode: str, limit: int) -> list[SearchResult]:
        if mode == "bm25":
            return self.bm25.search(query, limit)
        if self.vector_retriever is None:
            raise NotImplementedError("Vector search is not configured")

        candidate_limit = max(50, limit * 10)
        vector_results = self.vector_retriever.search(query, candidate_limit)
        if mode == "vector":
            return vector_results[:limit]

        hybrid_results = reciprocal_rank_fusion(
            [self.bm25.search(query, candidate_limit), vector_results],
            limit=candidate_limit,
        )
        if mode == "hybrid":
            return hybrid_results[:limit]
        if mode == "reranked":
            if self.reranker is None:
                raise NotImplementedError("Reranking is not configured")
            return rerank(query, hybrid_results, self.reranker, limit=limit)
        raise ValueError(f"Unknown search mode: {mode}")
