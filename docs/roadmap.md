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

## Next engineering focus

- Make the Windows semantic profile startup path consistently observable and reliable.
- Add repeatable semantic smoke coverage once model initialization is stable on the target machine.
- Measure accuracy and p95 latency across BM25, vector, hybrid, and reranked modes on a larger corpus.

## Later deployment phase

- Choose a production vector database and persistent storage strategy.
- Configure production secrets, CORS origins, logging, and monitoring.
- Build and publish versioned images.
- Deploy the frontend and API separately with a managed model/runtime strategy.
