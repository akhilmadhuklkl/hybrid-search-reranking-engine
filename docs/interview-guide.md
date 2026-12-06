# Interview guide

## One-sentence explanation

This project compares exact keyword retrieval, semantic vector retrieval, hybrid rank fusion, and cross-encoder reranking on the same support knowledge base.

## Why combine BM25 and vectors?

BM25 is strong when the query contains an exact code, product name, or identifier. Vector search is stronger when the wording changes but the meaning stays similar. Combining both gives the system a way to preserve exact-match precision while recovering semantically related passages.

## Why rerank only a small candidate set?

A cross-encoder reads the query and each candidate passage together, which is more expensive than first-stage retrieval. Running it only on the top candidates keeps latency and compute cost controlled while improving the final ordering.

## How is quality measured?

The benchmark uses expected passage IDs. Recall@5 measures whether the right passage appears in the first five results. MRR rewards placing it near the top. p95 latency shows the slower end of normal requests, while zero-result queries reveal failures to retrieve anything.

## Main trade-off

BM25 is the lightweight default. Semantic search and reranking can improve meaning-based retrieval, but they require model downloads, more memory, and additional latency. The evaluation dashboard makes that accuracy-versus-cost trade-off visible instead of assuming the most complex model is always best.
