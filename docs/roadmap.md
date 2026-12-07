# Roadmap

## Completed

- BM25 retrieval with a persistent document store.
- Optional vector, hybrid, and reranked retrieval paths.
- Evaluation metrics and strategy comparison dashboard.
- Document indexing, editing, deletion, exports, and shareable search URLs.
- Standardized local ports, setup/start/stop/status scripts, and smoke tests.
- Docker Compose profiles, non-root containers, health checks, and build-context exclusions.
- GitHub Actions CI, dependency updates, contribution templates, security guidance, and documentation.
- Repeatable local benchmark command for comparing accuracy and latency across available modes.
- Expanded evaluation set with 18 exact-code, rare-term, and natural-language queries.
- Offline semantic startup with actionable model-cache diagnostics.
- Final local verification: 58 backend tests, frontend lint, and production build.

## Next engineering focus

- Run the semantic smoke test through the user’s VS Code session and record live vector, hybrid, and reranked metrics.
- Review benchmark results and tune fusion weights if hybrid retrieval needs improvement.

## Later deployment phase

- Choose a production vector database and persistent storage strategy.
- Configure production secrets, CORS origins, logging, and monitoring.
- Build and publish versioned images.
- Deploy the frontend and API separately with a managed model/runtime strategy.
