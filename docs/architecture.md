# Architecture

```text
Next.js UI → FastAPI API → BM25 + Qdrant → Reciprocal Rank Fusion → Cross-Encoder → Top results
```

The application exposes independent BM25 and vector baselines so that hybrid-search improvements can be measured rather than assumed.

## Request flow

1. The Next.js dashboard sends a search, document, or evaluation request to the FastAPI service.
2. FastAPI validates the request with Pydantic schemas and delegates retrieval to `SearchService`.
3. BM25 scores exact terms and identifiers. When the semantic profile is enabled, Qdrant retrieves vector-nearest passages using Sentence Transformers embeddings.
4. Hybrid mode combines the independent rankings with Reciprocal Rank Fusion. Reranked mode sends the hybrid candidates through a compact Cross-Encoder and returns the final ordering.
5. The API returns passages, retrieval metadata, latency, and evaluation metrics for the dashboard.

## Evaluation flow

The benchmark queries in `data/raw/evaluation_queries.json` contain an expected passage ID. The evaluation service runs each query through the selected mode and reports Recall@5, MRR, p95 latency, reranking cost, and zero-result count. The comparison endpoint repeats the same query set across every available mode so accuracy and latency can be compared on identical inputs.
