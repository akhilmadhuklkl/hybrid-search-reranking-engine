from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .schemas import IndexRequest, IndexResponse, SearchRequest, SearchResponse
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
search_service = SearchService()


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
