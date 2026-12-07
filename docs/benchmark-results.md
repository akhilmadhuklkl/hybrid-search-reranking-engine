# Benchmark results

Baseline run: 2026-12-07, local CPU profile, cached MiniLM models, 18 evaluation queries, top 5 results.

| Mode | Recall@5 | MRR | p95 latency | Rerank cost |
| --- | ---: | ---: | ---: | ---: |
| BM25 | 1.00 | 0.92 | 0.37 ms | — |
| Vector | 1.00 | 1.00 | 23.89 ms | — |
| Hybrid | 1.00 | 0.97 | 23.09 ms | — |
| Reranked | 1.00 | 1.00 | 113.32 ms | — |

The results show that semantic retrieval improves ranking quality on this evaluation set, while reranking adds a substantial CPU latency cost. BM25 remains the fastest lightweight default. This is a local baseline, not a production capacity measurement.
