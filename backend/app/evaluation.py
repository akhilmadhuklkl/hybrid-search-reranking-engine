import math
from collections.abc import Sequence

from .schemas import EvaluationQuery, SearchResult


def recall_at_k(results: Sequence[SearchResult], relevant_ids: set[str], k: int = 5) -> float:
    if not relevant_ids or k < 1:
        return 0.0
    returned_ids = {result.passage.passage_id for result in results[:k]}
    return len(returned_ids & relevant_ids) / len(relevant_ids)


def reciprocal_rank(results: Sequence[SearchResult], relevant_ids: set[str]) -> float:
    for rank, result in enumerate(results, start=1):
        if result.passage.passage_id in relevant_ids:
            return 1.0 / rank
    return 0.0


def percentile(values: Sequence[float], percentile_value: float) -> float:
    if not values:
        return 0.0
    if not 0 <= percentile_value <= 100:
        raise ValueError("percentile must be between 0 and 100")
    ordered = sorted(values)
    index = max(0, math.ceil((percentile_value / 100) * len(ordered)) - 1)
    return float(ordered[index])


def evaluate_results(
    queries: Sequence[EvaluationQuery],
    result_lists: Sequence[Sequence[SearchResult]],
    latencies_ms: Sequence[float],
    *,
    k: int = 5,
) -> dict[str, float | int]:
    if len(queries) != len(result_lists) or len(queries) != len(latencies_ms):
        raise ValueError("queries, result_lists, and latencies_ms must have equal lengths")
    if not queries:
        return {"recall_at_k": 0.0, "mrr": 0.0, "p95_latency_ms": 0.0, "zero_result_queries": 0}

    recall_scores = []
    reciprocal_ranks = []
    zero_results = 0
    for query, results in zip(queries, result_lists, strict=True):
        relevant_ids = set(query.relevant_passage_ids)
        recall_scores.append(recall_at_k(results, relevant_ids, k))
        reciprocal_ranks.append(reciprocal_rank(results, relevant_ids))
        zero_results += int(not results)

    return {
        "recall_at_k": sum(recall_scores) / len(recall_scores),
        "mrr": sum(reciprocal_ranks) / len(reciprocal_ranks),
        "p95_latency_ms": percentile(latencies_ms, 95),
        "zero_result_queries": zero_results,
    }
