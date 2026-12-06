# Docker guide

## Lightweight profile

Start the default stack from the repository root:

```powershell
docker compose up --build
```

The browser uses `http://localhost:3005`, while the API is available at `http://127.0.0.1:8015/docs`. Docker maps those host ports to the containers’ internal frontend port `3000` and backend port `8000`.

The default profile disables AI models and uses BM25. It is the smallest and fastest profile for normal development.

## Semantic override

Start the optional semantic stack with:

```powershell
docker compose -f docker-compose.yml -f docker-compose.semantic.yml up --build
```

The override installs the semantic backend dependencies, enables CPU model loading, and mounts the `huggingface_cache` volume so model weights can be reused between restarts.

## Persistent data

- `document_storage` keeps locally indexed document data.
- `qdrant_storage` keeps the Qdrant collection.
- `huggingface_cache` keeps downloaded semantic model weights.

To stop containers without removing data, use `docker compose down`. Remove volumes only when you intentionally want to reset indexed documents, vectors, or model caches.
