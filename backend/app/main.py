import json
import time
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .evaluation import evaluate_results
from .schemas import EvaluationQuery, EvaluationRequest, EvaluationResponse, IndexRequest, IndexResponse, SearchRequest, SearchResponse
from .service import SearchService

app = FastAPI(
    title="Hybrid Search + Reranking Engine API",
    version="0.1.0",
    description="BM25, vector, hybrid, and reranked retrieval service.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
search_service = SearchService.from_environment()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "hybrid-search-api"}


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Hybrid Search + Reranking Engine API"}


@app.post("/search", response_model=SearchResponse)
def search(request: SearchRequest) -> SearchResponse:
    try:
        results = search_service.search(request.query, request.mode, request.limit)
    except NotImplementedError as error:
        raise HTTPException(status_code=501, detail=str(error)) from error
    return SearchResponse(query=request.query, mode=request.mode, results=results)


@app.post("/documents/index", response_model=IndexResponse)
def index_documents(request: IndexRequest) -> IndexResponse:
    documents_indexed, passages_indexed = search_service.index_documents(request.documents)
    return IndexResponse(documents_indexed=documents_indexed, passages_indexed=passages_indexed)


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
