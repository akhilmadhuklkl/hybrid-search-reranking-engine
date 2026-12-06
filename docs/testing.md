# Testing guide

## Backend tests

Run `backend\.venv\Scripts\python.exe -m pytest -q` from the `backend` directory. These tests exercise schemas, BM25 retrieval, vector retrieval with in-memory Qdrant, reranking, document persistence, API validation, and evaluation metrics without requiring a running server.

## Ruff

Run `backend\.venv\Scripts\python.exe -m ruff check .` to catch import-order, style, and common Python correctness issues.

## Frontend checks

From `frontend`, `npm run lint` checks React and Next.js code quality, while `npm run build` confirms TypeScript compilation and production bundling.

## Live smoke test

After starting the local services, run `scripts\smoke-test.ps1`. It checks the frontend, API proxy, health, capabilities, corpus, BM25 search, documents, evaluation, and comparison endpoints. Add `-RequireSemantic` when vector, hybrid, and reranked modes are enabled.

The consolidated `scripts\verify-local.ps1` command runs backend tests, frontend lint/build, and optionally the live smoke test in one workflow.
