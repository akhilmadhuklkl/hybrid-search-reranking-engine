from app.retrieval import BM25Retriever, tokenize
from app.schemas import Passage


def passage(passage_id: str, text: str) -> Passage:
    return Passage(
        passage_id=passage_id,
        document_id=passage_id,
        title=passage_id,
        text=text,
        category="test",
        source="test.md",
        chunk_index=0,
    )


def test_tokenizer_keeps_error_codes_as_searchable_tokens() -> None:
    assert "p-104" in tokenize("Payment failed with P-104")


def test_bm25_ranks_exact_code_match_first() -> None:
    retriever = BM25Retriever([
        passage("one", "Payment provider declined the transaction"),
        passage("two", "Payment error P-104 means billing address verification failed"),
    ])

    results = retriever.search("What does P-104 mean?", limit=2)

    assert results[0].passage.passage_id == "two"
    assert results[0].retrieval_method == "bm25"
    assert results[0].rank == 1


def test_empty_query_returns_no_results() -> None:
    retriever = BM25Retriever([passage("one", "A searchable passage")])
    assert retriever.search("   ") == []
