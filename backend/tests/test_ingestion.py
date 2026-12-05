from app.ingestion import chunk_document
from app.schemas import Document


def test_chunk_document_preserves_identity_and_metadata() -> None:
    document = Document(
        document_id="doc-001",
        title="Refunds",
        text="one two three four five six",
        category="billing",
        source="support.md",
    )

    passages = chunk_document(document, words_per_chunk=3)

    assert [passage.passage_id for passage in passages] == [
        "doc-001::chunk-0",
        "doc-001::chunk-1",
    ]
    assert passages[0].text == "one two three"
    assert passages[1].document_id == "doc-001"
    assert passages[1].category == "billing"
