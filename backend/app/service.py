import json
import os
from pathlib import Path

from .document_store import JsonDocumentStore
from .hybrid_search import reciprocal_rank_fusion
from .ingestion import chunk_documents
from .reranking import CrossEncoderReranker, rerank
from .retrieval import BM25Retriever
from .schemas import Document, SearchResult
from .vector_search import QdrantVectorRetriever, SentenceTransformerEmbedder


def create_qdrant_client(url: str):
    """Create a remote or local in-memory Qdrant client from configuration."""
    from qdrant_client import QdrantClient

    if url == ":memory:":
        return QdrantClient(":memory:")
    return QdrantClient(url=url)


class SearchService:
    @classmethod
    def from_environment(cls) -> "SearchService":
        service = cls(document_store=JsonDocumentStore(os.environ["DOCUMENT_STORE_PATH"]) if os.getenv("DOCUMENT_STORE_PATH") else None)
        if os.getenv("ENABLE_AI_MODELS", "false").lower() != "true":
            return service

        device = os.getenv("MODEL_DEVICE", "cpu")
        embedding_model = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
        reranker_model = os.getenv("RERANKER_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")
        try:
            embedder = SentenceTransformerEmbedder(embedding_model, device)
            vector_retriever = QdrantVectorRetriever(
                service.passages,
                embedder,
                create_qdrant_client(os.getenv("QDRANT_URL", "http://localhost:6333")),
                os.getenv("QDRANT_COLLECTION", "documents"),
            )
            reranker = CrossEncoderReranker(reranker_model, device)
        except Exception as exc:
            cache_hint = os.getenv("HF_HOME", "the default Hugging Face cache")
            offline_hint = "HF_HUB_OFFLINE=true; " if os.getenv("HF_HUB_OFFLINE") == "true" else ""
            raise RuntimeError(
                f"Semantic models could not start ({offline_hint}cache: {cache_hint}). "
                f"Check cached models '{embedding_model}' and '{reranker_model}', then run setup-local.ps1 -Semantic."
            ) from exc
        return cls(service.passages, vector_retriever=vector_retriever, reranker=reranker, document_store=service.document_store)

    def __init__(self, passages=None, vector_retriever=None, reranker=None, document_store=None) -> None:
        self.document_store = document_store
        if passages is None:
            documents_path = Path(__file__).parents[2] / "data" / "raw" / "documents.json"
            documents = [Document.model_validate(item) for item in json.loads(documents_path.read_text(encoding="utf-8"))]
            if self.document_store is not None:
                persisted = {document.document_id: document for document in self.document_store.load()}
                documents = [persisted.get(document.document_id, document) for document in documents] + [document for document in persisted.values() if document.document_id not in {base.document_id for base in documents}]
            self.documents = documents
            passages = chunk_documents(documents)
        else:
            self.documents = []
        self.passages = passages
        self.bm25 = BM25Retriever(passages)
        self.vector_retriever = vector_retriever
        self.reranker = reranker

    def index_documents(self, documents: list[Document]) -> tuple[int, int]:
        new_passages = chunk_documents(documents)
        replaced_document_ids = {document.document_id for document in documents}
        retained_passages = [passage for passage in self.passages if passage.document_id not in replaced_document_ids]
        passages = retained_passages + new_passages
        self.passages = passages
        if self.document_store is not None:
            self.document_store.upsert(documents)
        self.documents = [document for document in self.documents if document.document_id not in replaced_document_ids] + documents
        self.bm25 = BM25Retriever(passages)
        if self.vector_retriever is not None:
            self.vector_retriever.reindex(passages)
        return len(documents), len(new_passages)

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

    def delete_document(self, document_id: str) -> bool:
        retained_passages = [passage for passage in self.passages if passage.document_id != document_id]
        if len(retained_passages) == len(self.passages):
            return False
        self.passages = retained_passages
        self.documents = [document for document in self.documents if document.document_id != document_id]
        if self.document_store is not None:
            self.document_store.delete(document_id)
        self.bm25 = BM25Retriever(self.passages)
        if self.vector_retriever is not None:
            self.vector_retriever.reindex(self.passages)
        return True
