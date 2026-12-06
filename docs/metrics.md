# Retrieval metrics

## Recall@5

Recall@5 is the fraction of benchmark queries where the expected passage appears somewhere in the first five results. If the correct passage appears for 8 of 10 queries, Recall@5 is `0.80`.

## Mean Reciprocal Rank

MRR measures how high the correct passage appears. A first-place result contributes `1.0`, a second-place result contributes `0.5`, and a fifth-place result contributes `0.2`. The evaluator averages those reciprocal ranks across queries.

## p95 latency

p95 latency is the response time below which 95% of measured queries complete. It highlights the slower tail better than a simple average, which can hide occasional expensive requests.

## Rerank cost

Rerank cost records the extra work of applying the cross-encoder after first-stage retrieval. It is useful when deciding whether a quality improvement is worth the added compute and latency.

## Zero-result queries

This counts queries that return no passages. A zero-result rate of zero is desirable for the benchmark, but it should be considered alongside ranking quality because returning weak results is not the same as finding the correct passage.
