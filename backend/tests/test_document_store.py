from app.document_store import JsonDocumentStore
from app.schemas import Document


def test_document_store_persists_and_upserts_documents(tmp_path) -> None:
    store = JsonDocumentStore(str(tmp_path / "documents.json"))
    original = Document(document_id="one", title="Old", text="old", category="test", source="old.md")
    updated = Document(document_id="one", title="New", text="new", category="test", source="new.md")
    second = Document(document_id="two", title="Two", text="two", category="test", source="two.md")

    store.upsert([original])
    store.upsert([updated, second])

    documents = store.load()
    assert {document.document_id for document in documents} == {"one", "two"}
    assert next(document for document in documents if document.document_id == "one").title == "New"
