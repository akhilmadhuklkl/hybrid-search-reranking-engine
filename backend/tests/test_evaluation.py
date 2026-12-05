import pytest

from app.evaluation import evaluate_results, percentile, recall_at_k, reciprocal_rank
from app.schemas import EvaluationQuery, Passage, SearchResult


def result(passage_id: str) -> SearchResult:
    passage = Passage(document_id=passage_id, passage_id=passage_id, title=passage_id, text="text", category="test", source="test", chunk_index=0)
    return SearchResult(passage=passage, score=1.0, rank=1, retrieval_method="test")


def test_recall_and_mrr_measure_result_quality() -> None:
    results = [result("wrong"), result("answer")]
    assert recall_at_k(results, {"answer"}, k=5) == 1.0
    assert reciprocal_rank(results, {"answer"}) == 0.5


def test_evaluation_reports_latency_and_zero_results() -> None:
    queries = [
        EvaluationQuery(query_id="q1", query="one", relevant_passage_ids=["answer"]),
        EvaluationQuery(query_id="q2", query="two", relevant_passage_ids=["missing"]),
    ]
    metrics = evaluate_results(queries, [[result("answer")], []], [10.0, 40.0])

    assert metrics["recall_at_k"] == 0.5
    assert metrics["mrr"] == 0.5
    assert metrics["p95_latency_ms"] == 40.0
    assert metrics["zero_result_queries"] == 1


def test_percentile_validates_input() -> None:
    assert percentile([10.0, 20.0, 30.0, 40.0], 95) == 40.0
    with pytest.raises(ValueError):
        percentile([1.0], 101)
