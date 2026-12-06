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

### Notes

- The default local profile uses BM25 and the standard ports frontend `3005` and backend `8015`.
- Semantic models are optional and require additional disk space and startup time.
