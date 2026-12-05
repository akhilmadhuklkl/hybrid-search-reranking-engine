$ErrorActionPreference = "Stop"

$checks = @(
  @{ Name = "Frontend"; Url = "http://localhost:3000/" },
  @{ Name = "API health through frontend"; Url = "http://localhost:3000/api/health" },
  @{ Name = "API capabilities through frontend"; Url = "http://localhost:3000/api/capabilities" },
  @{ Name = "Corpus stats through frontend"; Url = "http://localhost:3000/api/stats" }
)

foreach ($check in $checks) {
  $response = Invoke-WebRequest -UseBasicParsing $check.Url
  if ($response.StatusCode -ne 200) { throw "$($check.Name) returned HTTP $($response.StatusCode)" }
  Write-Output "PASS: $($check.Name) ($($response.StatusCode))"
}

$search = Invoke-RestMethod -Method Post -Uri "http://localhost:3000/api/search" -ContentType "application/json" -Body (@{ query = "payment error P-104"; mode = "bm25"; limit = 5 } | ConvertTo-Json)
if ($search.results.Count -lt 1 -or $search.results[0].passage.document_id -ne "support-002") {
  throw "BM25 smoke search did not return support-002 first"
}
Write-Output "PASS: BM25 search returned support-002 first ($($search.latency_ms.ToString('0.0')) ms)"

$evaluation = Invoke-RestMethod -Method Post -Uri "http://localhost:3000/api/evaluation/run" -ContentType "application/json" -Body (@{ mode = "bm25"; limit = 5 } | ConvertTo-Json)
if ($evaluation.query_count -lt 1 -or $evaluation.recall_at_k -lt 0 -or $evaluation.mrr -lt 0 -or $evaluation.p95_latency_ms -lt 0) {
  throw "BM25 evaluation smoke check returned invalid metrics"
}
Write-Output "PASS: BM25 evaluation returned $($evaluation.query_count) queries (Recall@5 $($evaluation.recall_at_k.ToString('0.00')), MRR $($evaluation.mrr.ToString('0.00')))"

$comparison = Invoke-RestMethod -Method Post -Uri "http://localhost:3000/api/evaluation/compare" -ContentType "application/json" -Body (@{ limit = 5 } | ConvertTo-Json)
if ($comparison.results.Count -lt 1 -or -not ($comparison.results.mode -contains "bm25")) {
  throw "Strategy comparison smoke check did not return BM25"
}
Write-Output "PASS: strategy comparison returned $($comparison.results.Count) available mode(s)"

Write-Output "Smoke checks passed."
