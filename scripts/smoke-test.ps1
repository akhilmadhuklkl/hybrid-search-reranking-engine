param([string]$BaseUrl = "http://localhost:3000", [switch]$RequireSemantic)
$ErrorActionPreference = "Stop"

$checks = @(
  @{ Name = "Frontend"; Url = "$BaseUrl/" },
  @{ Name = "API health through frontend"; Url = "$BaseUrl/api/health" },
  @{ Name = "API capabilities through frontend"; Url = "$BaseUrl/api/capabilities" },
  @{ Name = "Corpus stats through frontend"; Url = "$BaseUrl/api/stats" },
  @{ Name = "Indexed documents through frontend"; Url = "$BaseUrl/api/documents" }
)

foreach ($check in $checks) {
  $response = Invoke-WebRequest -UseBasicParsing $check.Url
  if ($response.StatusCode -ne 200) { throw "$($check.Name) returned HTTP $($response.StatusCode)" }
  if ($check.Name -eq "Frontend" -and $response.Content -notmatch "HYBRID SEARCH") { throw "Frontend page did not contain the expected application title" }
  Write-Output "PASS: $($check.Name) ($($response.StatusCode))"
}

$health = Invoke-RestMethod -Uri "$BaseUrl/api/health"
if ($health.status -ne "ok" -or [string]::IsNullOrWhiteSpace($health.version)) {
  throw "Health smoke check returned an invalid API version"
}
Write-Output "PASS: health returned API version $($health.version)"

$search = Invoke-RestMethod -Method Post -Uri "$BaseUrl/api/search" -ContentType "application/json" -Body (@{ query = "payment error P-104"; mode = "bm25"; limit = 5 } | ConvertTo-Json)
if ($search.results.Count -lt 1 -or $search.results[0].passage.document_id -ne "support-002") {
  throw "BM25 smoke search did not return support-002 first"
}
Write-Output "PASS: BM25 search returned support-002 first ($($search.latency_ms.ToString('0.0')) ms)"

$document = Invoke-RestMethod -Uri "$BaseUrl/api/documents/support-002"
if ($document.document_id -ne "support-002" -or [string]::IsNullOrWhiteSpace($document.text)) {
  throw "Document detail smoke check returned incomplete support-002 data"
}
Write-Output "PASS: document detail returned support-002 content"

if ($RequireSemantic) {
  $capabilities = Invoke-RestMethod -Uri "$BaseUrl/api/capabilities"
  foreach ($mode in @("vector", "hybrid", "reranked")) {
    if (-not $capabilities.$mode) { throw "Semantic mode '$mode' is not available" }
    $semanticSearch = Invoke-RestMethod -Method Post -Uri "$BaseUrl/api/search" -ContentType "application/json" -Body (@{ query = "payment error P-104"; mode = $mode; limit = 5 } | ConvertTo-Json)
    if ($semanticSearch.results.Count -lt 1 -or $semanticSearch.results[0].passage.document_id -ne "support-002") { throw "$mode smoke search did not return support-002 first" }
    Write-Output "PASS: $mode search returned support-002 first ($($semanticSearch.latency_ms.ToString('0.0')) ms)"
  }
}

$evaluation = Invoke-RestMethod -Method Post -Uri "$BaseUrl/api/evaluation/run" -ContentType "application/json" -Body (@{ mode = "bm25"; limit = 5 } | ConvertTo-Json)
if ($evaluation.query_count -lt 1 -or $evaluation.recall_at_k -lt 0 -or $evaluation.mrr -lt 0 -or $evaluation.p95_latency_ms -lt 0) {
  throw "BM25 evaluation smoke check returned invalid metrics"
}
Write-Output "PASS: BM25 evaluation returned $($evaluation.query_count) queries (Recall@5 $($evaluation.recall_at_k.ToString('0.00')), MRR $($evaluation.mrr.ToString('0.00')))"

$comparison = Invoke-RestMethod -Method Post -Uri "$BaseUrl/api/evaluation/compare" -ContentType "application/json" -Body (@{ limit = 5 } | ConvertTo-Json)
if ($comparison.results.Count -lt 1 -or -not ($comparison.results.mode -contains "bm25")) {
  throw "Strategy comparison smoke check did not return BM25"
}
Write-Output "PASS: strategy comparison returned $($comparison.results.Count) available mode(s)"

Write-Output "Smoke checks passed."
