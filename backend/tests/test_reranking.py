import pytest

from app.reranking import rerank
from app.schemas import Passage, SearchResult


class FakeScorer:
    def predict(self, pairs: list[tuple[str, str]]) -> list[float]:
        return [1.0 if "correct" in passage else 0.1 for _, passage in pairs]


def result(passage_id: str, text: str) -> SearchResult:
    passage = Passage(
        document_id=passage_id,
        passage_id=passage_id,
        title=passage_id,
        text=text,
        category="test",
        source="test",
        chunk_index=0,
    )
    return SearchResult(passage=passage, score=0.5, rank=1, retrieval_method="hybrid")


def test_reranker_promotes_jointly_relevant_passage() -> None:
    results = rerank(
        "What is the answer?",
        [result("weak", "unrelated passage"), result("strong", "correct passage")],
        FakeScorer(),
        limit=2,
    )

    assert results[0].passage.passage_id == "strong"
    assert results[0].retrieval_method == "reranker"
    assert results[0].rank == 1
    assert results[0].score == 1.0


def test_reranker_requires_one_score_per_candidate() -> None:
    class BrokenScorer:
        def predict(self, pairs: list[tuple[str, str]]) -> list[float]:
            return []

    with pytest.raises(ValueError, match="one score"):
        rerank("query", [result("one", "text")], BrokenScorer())
