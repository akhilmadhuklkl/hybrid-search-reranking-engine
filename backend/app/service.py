import json
from pathlib import Path

from .ingestion import chunk_documents
from .retrieval import BM25Retriever
from .schemas import Document, SearchResult


class SearchService:
    def __init__(self, passages=None) -> None:
        if passages is None:
            documents_path = Path(__file__).parents[2] / "data" / "raw" / "documents.json"
            documents = [Document.model_validate(item) for item in json.loads(documents_path.read_text(encoding="utf-8"))]
            passages = chunk_documents(documents)
        self.bm25 = BM25Retriever(passages)

    def search(self, query: str, mode: str, limit: int) -> list[SearchResult]:
        if mode != "bm25":
            raise NotImplementedError(f"Search mode '{mode}' will be enabled in the next integration task")
        return self.bm25.search(query, limit)
