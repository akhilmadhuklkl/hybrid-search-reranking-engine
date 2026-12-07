# Hybrid Search + Reranking Engine

[![CI](https://github.com/akhilmadhuklkl/hybrid-search-reranking-engine/actions/workflows/ci.yml/badge.svg)](https://github.com/akhilmadhuklkl/hybrid-search-reranking-engine/actions/workflows/ci.yml)

A production-style information retrieval application that combines BM25 keyword search, vector search, Reciprocal Rank Fusion, and cross-encoder reranking.

## Project status

✅ Working local retrieval application with BM25, optional vector search, hybrid RRF fusion, cross-encoder reranking, document indexing, and evaluation dashboards.

Every push and pull request runs backend tests, Ruff, frontend lint/build checks, and Docker Compose validation through GitHub Actions.

Project resources: [contributing guide](CONTRIBUTING.md) · [security policy](SECURITY.md) · [code of conduct](CODE_OF_CONDUCT.md) · [changelog](CHANGELOG.md) · [roadmap](docs/roadmap.md) · [architecture notes](docs/architecture.md) · [data model](docs/data-model.md) · [API reference](docs/api.md) · [metrics guide](docs/metrics.md) · [benchmark results](docs/benchmark-results.md) · [semantic profile](docs/semantic-profile.md) · [testing guide](docs/testing.md) · [Docker guide](docs/docker.md) · [release checklist](docs/release-checklist.md) · [interview guide](docs/interview-guide.md)

## Technology stack

- Frontend: Next.js, React, TypeScript, responsive CSS
- Backend: Python, FastAPI, Pydantic
- Keyword retrieval: BM25
- Vector retrieval: Qdrant
- Embeddings: Sentence Transformers
- Reranking: Cross-Encoder
- Local services: Docker Compose

## Current features

- BM25-only, vector-only, hybrid, and hybrid-plus-reranking search
- Document indexing and metadata management
- Result metadata, retrieval method, score, rank, and measured search latency
- Recall@5, MRR, p95 latency, reranking cost, and zero-result metrics
- Interactive search and evaluation dashboard
- Configurable result count, passage copying, and JSON metric exports

## Local development

### Lightweight BM25 stack

```bash
docker compose up -d
```

Start the complete local stack:

```bash
docker compose up --build
```

The default stack uses BM25 and does not download the semantic-model runtime. To enable lightweight CPU vector search and reranking later, install the optional backend extra with `pip install -e "backend[semantic]"` and set `ENABLE_AI_MODELS=true`. The semantic extra pins Transformers to the stable 4.x line for Windows CPU compatibility.

To run the AI-enabled Docker profile, use the Compose override below. The first build downloads the model runtime and model weights, so it requires substantially more disk space and startup time:

```bash
docker compose -f docker-compose.yml -f docker-compose.semantic.yml up --build
```

Open the web app at `http://localhost:3005` and the local API documentation at `http://127.0.0.1:8015/docs`.

Run the API from `backend/`:

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e .
fastapi dev app/main.py --host 127.0.0.1 --port 8015
```

Run the web app from `frontend/`:

```bash
npm install
npm run dev
```

On Windows, the local services can also be started together from the repository root:

```powershell
.\scripts\start-local.ps1
```

To stop only the project services on the standard ports, run `.\scripts\stop-local.ps1`.

To inspect their current state without changing anything, run `.\scripts\status-local.ps1`.

Startup output is also saved under `.local-logs/` for troubleshooting and is ignored by Git.

To start the compact semantic profile without Docker, use in-memory Qdrant:

```powershell
.\scripts\start-local.ps1 -Semantic
```

If either port is busy, provide alternatives:

```powershell
.\scripts\start-local.ps1 -BackendPort 8015 -FrontendPort 3005
```

For a backend running at a different address, copy `frontend/.env.example` to `frontend/.env.local` and update `NEXT_PUBLIC_API_URL`. The example uses `http://127.0.0.1:8015` for Windows machines where port 8000 is reserved. Docker routes browser requests through the frontend `/api` path to avoid host-to-container networking issues.

If the frontend origin changes, update `CORS_ORIGINS` in the backend environment. Multiple origins can be separated with commas.

The local API health check is available at `http://127.0.0.1:8015/health`.

After starting Docker, run the Windows smoke checks from the repository root:

```powershell
.\scripts\smoke-test.ps1
```

To check another frontend address, pass `-BaseUrl`, for example `.\scripts\smoke-test.ps1 -BaseUrl http://localhost:3100`.

When the semantic Docker profile is running, include `-RequireSemantic` to verify vector, hybrid, and reranked searches too.

The semantic profile stores downloaded model weights in a Docker volume named `huggingface_cache`, so later restarts reuse the local weights.

For a local semantic experiment without Docker, set `QDRANT_URL=:memory:`. This keeps the vector collection in process memory and requires rebuilding it whenever the backend restarts.

Set `HF_HOME=.hf-cache` to keep downloaded model weights inside the project cache directory. This directory is ignored by Git.

Set `DOCUMENT_STORE_PATH` to choose where locally indexed documents are persisted. Docker uses `/data/documents.json` inside the persistent `document_storage` volume.

### Search API examples

Check which retrieval modes are available:

```bash
curl http://127.0.0.1:8015/capabilities
```

Run a BM25 search:

```bash
curl -X POST http://127.0.0.1:8015/search \
  -H "Content-Type: application/json" \
  -d '{"query":"payment error P-104","mode":"bm25","limit":5}'
```

The response includes ranked passages and `latency_ms`. Vector, hybrid, and reranked modes become available when the semantic Docker override is enabled.

### Web app productivity features

- Choose 5, 10, or 20 results from the result-count selector. The selection is remembered locally and is used by search, evaluation, and comparison requests.
- Press `/` anywhere outside a text field to focus the search box.
- Use `Copy` on a result card to copy its title and passage text.
- Search URLs include the query, mode, and result limit; use `Copy link` to share the current search.
- Use `Export JSON` after running an evaluation or comparison to download the measured metrics for later review.
- Use `View` and `Edit` in the indexed-document list to inspect or update a document. Saving with the same document ID replaces its searchable content.

Inspect the indexed corpus:

```bash
curl http://127.0.0.1:8015/stats
```

`POST /documents/index` returns both the number of newly indexed documents/passages and the updated `total_documents` and `total_passages` values.

Documents must contain non-blank values for their ID, title, text, category, and source. The API trims surrounding whitespace and rejects values that are too long before indexing. The web form asks for the document ID so the same document can be updated or deleted later.

List indexed document metadata:

```bash
curl http://127.0.0.1:8015/documents
```

Retrieve one complete document by ID:

```bash
curl http://127.0.0.1:8015/documents/<document-id>
```

Delete a document by ID and rebuild the searchable indexes:

```bash
curl -X DELETE http://127.0.0.1:8015/documents/<document-id>
```

### Verification

From the repository root:

```powershell
$env:PYTHONPATH="backend"
python -m pytest backend/tests -q
cd frontend
npm run build
```

Or run the consolidated local verification command:

```powershell
.\scripts\verify-local.ps1
```

Add `-RunSmokeTest` after starting the services to include live API and UI checks. Add `-RequireSemantic` when the semantic profile is running.

To compare available retrieval strategies from a running app:

```powershell
.\scripts\benchmark-local.ps1
```

Sample documents and evaluation queries live in `data/raw/`. The backend indexes the sample corpus at startup and refreshes both keyword and vector indexes when documents are submitted through the indexing form or `/documents/index` endpoint.

### Windows troubleshooting

The standard local ports are frontend `3005` and backend `8015`. Start both services from the repository root with:

```powershell
.\scripts\start-local.ps1
```

For a fresh checkout, run `.\scripts\setup-local.ps1` first to create the Python environment and install both backend and frontend dependencies. Add `-Semantic` when you want to install the optional compact embedding and reranking models.

Confirm the API is responding before opening the UI:

```powershell
curl.exe --fail http://127.0.0.1:8015/health
```

Then run the complete local smoke test:

```powershell
.\scripts\smoke-test.ps1
```

If a port is occupied, the startup script reports the owning process ID. Stop only that project process or choose another pair, for example `-BackendPort 8016 -FrontendPort 3006`. The semantic profile is optional and downloads model weights on first use; BM25 remains the recommended low-disk profile for everyday development.

Docker uses the same host ports: `http://localhost:3005` for the web app and `http://127.0.0.1:8015/docs` for the API. The container-internal ports remain `3000` and `8000`.

## License

MIT
