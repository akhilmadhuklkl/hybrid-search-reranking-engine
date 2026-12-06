# Data model

## Documents

A document is the user-facing knowledge-base record. It has a stable `document_id`, title, full text, category, and source. Documents are persisted by the local JSON document store so they can be listed, viewed, edited, or deleted from the dashboard.

## Passages

Search operates on passages rather than whole documents. The indexer splits long document text into small chunks and assigns each passage a stable `passage_id` and `chunk_index`. Each passage keeps the parent document ID, title, category, and source so search results can show useful context and link back to the original document.

BM25 indexes passage text for exact terms and codes. The optional semantic profile creates one vector per passage and stores it in Qdrant. Hybrid and reranked searches use the same passage IDs across retrieval stages, which makes ranking comparisons measurable.

## Evaluation queries

Each benchmark query contains a natural-language query and the expected passage ID. The evaluator checks whether that passage appears in the top-k results, where it appears in the ranking, how long retrieval took, and whether the search returned nothing. This produces Recall@5, MRR, p95 latency, and zero-result metrics.
