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

Start Qdrant:

```bash
docker compose up -d
```

Start the complete local stack:

```bash
docker compose up --build
```

The default stack uses BM25 and does not download the semantic-model runtime. To enable lightweight CPU vector search and reranking later, install the optional backend extra with `pip install -e "backend[semantic]"` and set `ENABLE_AI_MODELS=true`.

To run the AI-enabled Docker profile, use the Compose override below. The first build downloads the model runtime and model weights, so it requires substantially more disk space and startup time:

```bash
docker compose -f docker-compose.yml -f docker-compose.semantic.yml up --build
```

Open the web app at `http://localhost:3000` and the API documentation at `http://localhost:8000/docs`.

Run the API from `backend/`:

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
fastapi dev app/main.py
```

Run the web app from `frontend/`:

```bash
npm install
npm run dev
```

The API health check is available at `http://localhost:8000/health`.

Sample documents and evaluation queries live in `data/raw/`. The ingestion module currently provides deterministic word-based passage chunking while the retrieval indexes are being implemented.

## License

MIT
