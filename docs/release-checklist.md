# Release checklist

Deployment is intentionally a later phase. Before deploying, confirm:

- [ ] `git status` contains only intentional changes.
- [ ] Backend tests pass with `.\venv\Scripts\python.exe -m pytest -q`.
- [ ] Ruff passes with `.\venv\Scripts\python.exe -m ruff check .`.
- [ ] Frontend lint and production build pass with `npm run lint` and `npm run build`.
- [ ] `docker compose config --quiet` passes for both profiles.
- [ ] The standard local smoke test passes against the BM25 profile.
- [ ] Semantic smoke checks pass if semantic search is included in the release.
- [ ] Production CORS origins and API URLs are explicitly configured.
- [ ] Persistent document, vector, and model storage is backed up or intentionally disposable.
- [ ] Secrets are supplied through the hosting platform, never committed to Git.
- [ ] README, changelog, and API documentation describe the release behavior.

## Current local readiness

- Backend test suite: 58 passing.
- Frontend lint and production build: passing.
- Semantic cached-model smoke test: passing for vector, hybrid, and reranked modes.
- Semantic 18-query benchmark: recorded in [benchmark results](benchmark-results.md).
