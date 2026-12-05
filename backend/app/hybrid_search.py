from collections.abc import Iterable

from .schemas import SearchResult


def reciprocal_rank_fusion(
    result_lists: Iterable[list[SearchResult]],
    *,
    weights: Iterable[float] | None = None,
    k: int = 60,
    limit: int = 5,
) -> list[SearchResult]:
    """Merge ranked lists without comparing incompatible BM25/vector scores."""
    if k < 1 or limit < 1:
        raise ValueError("k and limit must be positive")

    lists = list(result_lists)
    fusion_weights = list(weights) if weights is not None else [1.0] * len(lists)
    if len(fusion_weights) != len(lists):
        raise ValueError("weights must match the number of result lists")

    by_passage_id: dict[str, SearchResult] = {}
    fused_scores: dict[str, float] = {}
    methods: dict[str, set[str]] = {}

    for result_list, weight in zip(lists, fusion_weights, strict=True):
        for rank, result in enumerate(result_list, start=1):
            passage_id = result.passage.passage_id
            fused_scores[passage_id] = fused_scores.get(passage_id, 0.0) + weight / (k + rank)
            by_passage_id.setdefault(passage_id, result)
            methods.setdefault(passage_id, set()).add(result.retrieval_method)

    ranked = sorted(fused_scores, key=lambda passage_id: fused_scores[passage_id], reverse=True)
    return [
        by_passage_id[passage_id].model_copy(
            update={
                "score": fused_scores[passage_id],
                "rank": rank,
                "retrieval_method": "hybrid:" + "+".join(sorted(methods[passage_id])),
            }
        )
        for rank, passage_id in enumerate(ranked[:limit], start=1)
    ]
