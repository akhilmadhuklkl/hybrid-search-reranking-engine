import json
import os
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware

from .evaluation import evaluate_results
from .schemas import (
    CapabilitiesResponse,
    DeleteDocumentResponse,
    Document,
    DocumentsResponse,
    DocumentSummary,
    EvaluationComparisonResponse,
    EvaluationQuery,
    EvaluationRequest,
    EvaluationResponse,
    HealthResponse,
    IndexRequest,
    IndexResponse,
    RootResponse,
    SearchRequest,
    SearchResponse,
    StatsResponse,
)
from .service import SearchService

app = FastAPI(
    title="Hybrid Search + Reranking Engine API",
    version="0.1.0",
    description="BM25, vector, hybrid, and reranked retrieval service.",
)
API_VERSION = "0.1.0"
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:3005,http://127.0.0.1:3005").split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def add_timing_header(request: Request, call_next):
    started = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Process-Time-Ms"] = f"{(time.perf_counter() - started) * 1000:.2f}"
    return response
search_service = SearchService.from_environment()


@app.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(status="ok", service="hybrid-search-api", version=API_VERSION)


@app.get("/capabilities", response_model=CapabilitiesResponse)
def capabilities() -> CapabilitiesResponse:
    vector_enabled = search_service.vector_retriever is not None
    return CapabilitiesResponse(
        bm25=True,
        vector=vector_enabled,
        hybrid=vector_enabled,
        reranked=vector_enabled and search_service.reranker is not None,
    )


@app.get("/stats", response_model=StatsResponse)
def stats() -> StatsResponse:
    return StatsResponse(
        documents=len({passage.document_id for passage in search_service.passages}),
        passages=len(search_service.passages),
    )


@app.get("/documents", response_model=DocumentsResponse)
def list_documents() -> DocumentsResponse:
    documents = [
        DocumentSummary(document_id=document.document_id, title=document.title, category=document.category, source=document.source)
        for document in sorted(search_service.documents, key=lambda item: item.document_id)
    ]
    return DocumentsResponse(documents=documents)


@app.get("/documents/{document_id}", response_model=Document)
def get_document(document_id: str) -> Document:
    for document in search_service.documents:
        if document.document_id == document_id:
            return document
    raise HTTPException(status_code=404, detail="Document not found")


@app.delete("/documents/{document_id}", response_model=DeleteDocumentResponse)
def delete_document(document_id: str) -> DeleteDocumentResponse:
    if not search_service.delete_document(document_id):
        raise HTTPException(status_code=404, detail="Document not found")
    return DeleteDocumentResponse(
        document_id=document_id,
        deleted=True,
        total_documents=len({passage.document_id for passage in search_service.passages}),
        total_passages=len(search_service.passages),
    )


@app.get("/", response_model=RootResponse)
def root() -> RootResponse:
    return RootResponse(message="Hybrid Search + Reranking Engine API")


@app.post("/search", response_model=SearchResponse)
def search(request: SearchRequest) -> SearchResponse:
    started = time.perf_counter()
    try:
        results = search_service.search(request.query, request.mode, request.limit)
    except NotImplementedError as error:
        raise HTTPException(status_code=501, detail=str(error)) from error
    return SearchResponse(query=request.query, mode=request.mode, results=results, latency_ms=(time.perf_counter() - started) * 1000)


@app.post("/documents/index", response_model=IndexResponse)
def index_documents(request: IndexRequest) -> IndexResponse:
    documents_indexed, passages_indexed = search_service.index_documents(request.documents)
    return IndexResponse(
        documents_indexed=documents_indexed,
        passages_indexed=passages_indexed,
        total_documents=len({passage.document_id for passage in search_service.passages}),
        total_passages=len(search_service.passages),
    )


@app.post("/evaluation/run", response_model=EvaluationResponse)
def run_evaluation(request: EvaluationRequest) -> EvaluationResponse:
    queries_path = Path(__file__).parents[2] / "data" / "raw" / "evaluation_queries.json"
    queries = [EvaluationQuery.model_validate(item) for item in json.loads(queries_path.read_text(encoding="utf-8"))]
    result_lists = []
    latencies_ms = []
    try:
        for evaluation_query in queries:
            started = time.perf_counter()
            result_lists.append(search_service.search(evaluation_query.query, request.mode, request.limit))
            latencies_ms.append((time.perf_counter() - started) * 1000)
    except NotImplementedError as error:
        raise HTTPException(status_code=501, detail=str(error)) from error
    metrics = evaluate_results(queries, result_lists, latencies_ms, k=min(5, request.limit))
    return EvaluationResponse(mode=request.mode, query_count=len(queries), **metrics)


@app.post("/evaluation/compare", response_model=EvaluationComparisonResponse)
def compare_evaluation(request: EvaluationRequest) -> EvaluationComparisonResponse:
    queries_path = Path(__file__).parents[2] / "data" / "raw" / "evaluation_queries.json"
    queries = [EvaluationQuery.model_validate(item) for item in json.loads(queries_path.read_text(encoding="utf-8"))]
    reports = []
    available_modes = capabilities()
    for mode in ("bm25", "vector", "hybrid", "reranked"):
        if mode != "bm25" and not getattr(available_modes, mode):
            continue
        result_lists, latencies_ms = [], []
        for evaluation_query in queries:
            started = time.perf_counter()
            result_lists.append(search_service.search(evaluation_query.query, mode, request.limit))
            latencies_ms.append((time.perf_counter() - started) * 1000)
        metrics = evaluate_results(queries, result_lists, latencies_ms, k=min(5, request.limit))
        reports.append(EvaluationResponse(mode=mode, query_count=len(queries), **metrics))
    return EvaluationComparisonResponse(results=reports)
