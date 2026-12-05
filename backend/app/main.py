from fastapi import FastAPI

app = FastAPI(
    title="Hybrid Search + Reranking Engine API",
    version="0.1.0",
    description="BM25, vector, hybrid, and reranked retrieval service.",
)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "hybrid-search-api"}


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Hybrid Search + Reranking Engine API"}
