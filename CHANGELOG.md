# Changelog

All notable project changes are documented here.

## [0.1.0] - 2026-12-06

### Added

- BM25 keyword retrieval over the sample support corpus.
- Optional vector search, Reciprocal Rank Fusion, and cross-encoder reranking.
- FastAPI endpoints for search, capabilities, health, documents, statistics, and evaluation.
- Next.js dashboard for search, evaluation, comparison, document indexing, editing, deletion, exports, and shareable search URLs.
- Windows setup, startup, verification, and smoke-test scripts.
- Docker Compose profiles for lightweight and semantic development.
- GitHub Actions CI, Dependabot, contribution templates, security guidance, and repository ownership metadata.
- Expanded evaluation coverage to 18 support queries, including exact codes and rare terms.
- Added a repeatable local benchmark helper for Recall@5, MRR, p95 latency, and reranking cost.
- Improved Windows startup logging, port-specific Next.js caches, offline semantic startup, and model-load diagnostics.
- Verified the project with 58 backend tests, frontend lint, and a production build.

### Notes

- The default local profile uses BM25 and the standard ports frontend `3005` and backend `8015`.
- Semantic models are optional and require additional disk space and startup time.
- The semantic launcher uses cached models in Hugging Face offline mode when available.
