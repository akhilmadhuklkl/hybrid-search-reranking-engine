# API reference

The local API runs at `http://127.0.0.1:8015`. FastAPI also provides interactive documentation at `/docs`.

| Method | Endpoint | Purpose |
| --- | --- | --- |
| GET | `/health` | Confirm the service is running and return its version. |
| GET | `/capabilities` | Report which retrieval modes are available. |
| POST | `/search` | Search passages with `bm25`, `vector`, `hybrid`, or `reranked` mode. |
| GET | `/stats` | Return indexed document and passage counts. |
| GET | `/documents` | List indexed document metadata. |
| GET | `/documents/{document_id}` | Return one complete document. |
| POST | `/documents/index` | Create or replace a document and rebuild indexes. |
| DELETE | `/documents/{document_id}` | Delete a document and rebuild indexes. |
| POST | `/evaluation/run` | Evaluate one retrieval mode against benchmark queries. |
| POST | `/evaluation/compare` | Compare every retrieval mode available in the current profile. |

The frontend uses the same endpoints through its `/api/*` rewrite. In Docker, the browser talks to the frontend while the internal rewrite targets the backend service name.
