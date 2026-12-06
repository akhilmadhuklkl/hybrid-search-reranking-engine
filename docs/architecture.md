# Architecture

```text
Next.js UI → FastAPI API → BM25 + Qdrant → Reciprocal Rank Fusion → Cross-Encoder → Top results
```

The application exposes independent BM25 and vector baselines so that hybrid-search improvements can be measured rather than assumed.
