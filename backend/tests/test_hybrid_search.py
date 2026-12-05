import pytest

from app.hybrid_search import reciprocal_rank_fusion
from app.schemas import Passage, SearchResult


def result(passage_id: str, rank: int, method: str) -> SearchResult:
    passage = Passage(
        document_id=passage_id,
        passage_id=passage_id,
        title=passage_id,
        text=passage_id,
        category="test",
        source="test",
        chunk_index=0,
    )
    return SearchResult(passage=passage, score=1.0, rank=rank, retrieval_method=method)


def test_fusion_rewards_results_found_by_both_methods() -> None:
    merged = reciprocal_rank_fusion(
        [[result("shared", 2, "bm25"), result("keyword-only", 1, "bm25")],
         [result("shared", 1, "vector"), result("semantic-only", 2, "vector")]],
        k=1,
        limit=3,
    )

    assert merged[0].passage.passage_id == "shared"
    assert merged[0].retrieval_method == "hybrid:bm25+vector"
    assert merged[0].rank == 1


def test_weights_can_prioritize_keyword_results() -> None:
    merged = reciprocal_rank_fusion(
        [[result("exact", 1, "bm25")], [result("semantic", 1, "vector")]],
        weights=[2.0, 0.5],
        k=1,
        limit=2,
    )
    assert merged[0].passage.passage_id == "exact"


def test_fusion_rejects_mismatched_weights() -> None:
    with pytest.raises(ValueError, match="weights"):
        reciprocal_rank_fusion([[result("one", 1, "bm25")]], weights=[1.0, 2.0])
