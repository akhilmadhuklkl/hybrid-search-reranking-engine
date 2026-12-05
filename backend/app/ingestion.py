from collections.abc import Iterable

from .schemas import Document, Passage


def chunk_document(document: Document, words_per_chunk: int = 80) -> list[Passage]:
    """Split a document into deterministic, searchable word-based passages."""
    if words_per_chunk < 1:
        raise ValueError("words_per_chunk must be positive")

    words = document.text.split()
    chunks: list[Passage] = []
    for index in range(0, len(words), words_per_chunk):
        chunk_index = index // words_per_chunk
        chunks.append(
            Passage(
                passage_id=f"{document.document_id}::chunk-{chunk_index}",
                document_id=document.document_id,
                title=document.title,
                text=" ".join(words[index : index + words_per_chunk]),
                category=document.category,
                source=document.source,
                chunk_index=chunk_index,
            )
        )
    return chunks


def chunk_documents(documents: Iterable[Document], words_per_chunk: int = 80) -> list[Passage]:
    return [passage for document in documents for passage in chunk_document(document, words_per_chunk)]
