from collections.abc import Sequence
from typing import Protocol

from .schemas import SearchResult


class PairScorer(Protocol):
    def predict(self, pairs: Sequence[tuple[str, str]]) -> Sequence[float]: ...


class CrossEncoderReranker:
    """Production reranker backed by a Sentence Transformers CrossEncoder."""

    def __init__(self, model_name: str = "cross-encoder/ms-marco-MiniLM-L-6-v2", device: str = "cpu") -> None:
        from sentence_transformers import CrossEncoder

        self.model = CrossEncoder(model_name, device=device)

    def predict(self, pairs: Sequence[tuple[str, str]]) -> Sequence[float]:
        return self.model.predict(list(pairs)).tolist()


def rerank(
    query: str,
    candidates: list[SearchResult],
    scorer: PairScorer,
    *,
    limit: int = 5,
) -> list[SearchResult]:
    """Score retrieved candidates jointly with the query and return the best results."""
    if not query.strip() or not candidates:
        return []
    if limit < 1:
        raise ValueError("limit must be positive")

    scores = scorer.predict([(query, result.passage.text) for result in candidates])
    if len(scores) != len(candidates):
        raise ValueError("scorer must return one score per candidate")

    ranked = sorted(zip(candidates, scores, strict=True), key=lambda item: float(item[1]), reverse=True)
    return [
        result.model_copy(
            update={"score": float(score), "rank": rank, "retrieval_method": "reranker"}
        )
        for rank, (result, score) in enumerate(ranked[:limit], start=1)
    ]
