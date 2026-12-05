import re

from rank_bm25 import BM25Okapi

from .schemas import Passage, SearchResult

TOKEN_PATTERN = re.compile(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", re.IGNORECASE)


def tokenize(text: str) -> list[str]:
    return TOKEN_PATTERN.findall(text.lower())


class BM25Retriever:
    def __init__(self, passages: list[Passage]) -> None:
        if not passages:
            raise ValueError("At least one passage is required")
        self.passages = passages
        self._index = BM25Okapi([tokenize(passage.text) for passage in passages])

    def search(self, query: str, limit: int = 5) -> list[SearchResult]:
        if not query.strip():
            return []
        if limit < 1:
            raise ValueError("limit must be positive")

        query_tokens = tokenize(query)
        scores = self._index.get_scores(query_tokens)
        ranked_indexes = sorted(
            range(len(scores)),
            key=lambda index: (scores[index], len(set(query_tokens) & set(tokenize(self.passages[index].text)))),
            reverse=True,
        )
        return [
            SearchResult(
                passage=self.passages[index],
                score=float(scores[index]),
                rank=rank,
                retrieval_method="bm25",
            )
            for rank, index in enumerate(ranked_indexes[:limit], start=1)
        ]
