import json
from pathlib import Path

from .schemas import Document


class JsonDocumentStore:
    """Small local document store for preserving indexed documents across restarts."""

    def __init__(self, path: str) -> None:
        self.path = Path(path)

    def load(self) -> list[Document]:
        if not self.path.exists():
            return []
        return [Document.model_validate(item) for item in json.loads(self.path.read_text(encoding="utf-8"))]

    def upsert(self, documents: list[Document]) -> None:
        existing = {document.document_id: document for document in self.load()}
        existing.update({document.document_id: document for document in documents})
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps([document.model_dump() for document in existing.values()], indent=2), encoding="utf-8")
