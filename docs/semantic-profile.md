# Semantic profile

The default profile is BM25, which is fast, lightweight, and does not download model weights. The optional semantic profile adds vector search and cross-encoder reranking.

## Models

- Embeddings: `sentence-transformers/all-MiniLM-L6-v2`
- Reranker: `cross-encoder/ms-marco-MiniLM-L-6-v2`
- Device: CPU by default
- Vector store: Qdrant, or in-memory Qdrant for local experiments

## Setup

Install the optional dependencies:

```powershell
.\scripts\setup-local.ps1 -Semantic
```

Start the profile with separate ports if the BM25 app is already running:

```powershell
.\scripts\start-local.ps1 -Semantic -BackendPort 8016 -FrontendPort 3006
```

Verify all retrieval modes:

```powershell
.\scripts\verify-local.ps1 -RunSmokeTest -RequireSemantic -BaseUrl http://localhost:3006
```

The first semantic startup can take substantially longer because model weights must be loaded. Keep `HF_HOME` pointed at `.hf-cache` to reuse downloaded weights. If disk space or startup time matters more than semantic matching, use the default BM25 profile.

The semantic launcher enables Hugging Face offline mode. This prevents repeated network retries on restricted networks and makes incomplete model caches fail immediately. Run setup once while online if the model files are not already present.
