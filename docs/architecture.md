# Architecture

```text
Next.js UI → FastAPI API → BM25 + Qdrant → Reciprocal Rank Fusion → Cross-Encoder → Top results
```

The application will support independent baselines for BM25 and vector retrieval so that hybrid-search improvements can be measured rather than assumed.
