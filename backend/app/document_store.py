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
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
            return [Document.model_validate(item) for item in payload]
        except (json.JSONDecodeError, TypeError, ValueError) as error:
            raise RuntimeError(f"Document store is invalid: {self.path}") from error

    def _write(self, documents: list[Document]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary_path = self.path.with_suffix(f"{self.path.suffix}.tmp")
        temporary_path.write_text(json.dumps([document.model_dump() for document in documents], indent=2), encoding="utf-8")
        temporary_path.replace(self.path)

    def upsert(self, documents: list[Document]) -> None:
        existing = {document.document_id: document for document in self.load()}
        existing.update({document.document_id: document for document in documents})
        self._write(list(existing.values()))

    def delete(self, document_id: str) -> bool:
        documents = self.load()
        remaining = [document for document in documents if document.document_id != document_id]
        if len(remaining) == len(documents):
            return False
        self._write(remaining)
        return True
