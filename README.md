# Hybrid Search + Reranking Engine

A production-style information retrieval application that combines BM25 keyword search, vector search, Reciprocal Rank Fusion, and cross-encoder reranking.

## Project status

🚧 Initial setup — implementation starts next.

## Planned stack

- Frontend: Next.js, React, TypeScript, Tailwind CSS, shadcn/ui
- Backend: Python, FastAPI, Pydantic
- Keyword retrieval: BM25
- Vector retrieval: Qdrant
- Embeddings: Sentence Transformers
- Reranking: Cross-Encoder
- Local services: Docker Compose

## Planned features

- BM25-only, vector-only, hybrid, and hybrid-plus-reranking search
- Document indexing and metadata management
- Result explanations and score breakdowns
- Recall@5, MRR, p95 latency, reranking cost, and zero-result metrics
- Interactive search and evaluation dashboard

## Local development

Setup instructions will be added as the backend and frontend are implemented.

## License

MIT
