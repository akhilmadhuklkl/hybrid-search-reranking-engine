param([string]$BaseUrl = "http://localhost:3005", [switch]$RequireSemantic)
$ErrorActionPreference = "Stop"

function Invoke-ApiJson([string]$Uri, [string]$Method = "GET", [string]$Body = "") {
  $curlArgs = @("--fail-with-body", "--silent", "--show-error", "--max-time", "15", "--request", $Method, $Uri)
  if ($Body) { $curlArgs += @("--header", "Content-Type: application/json", "--data-raw", $Body) }
  $raw = & curl.exe @curlArgs
  if ($LASTEXITCODE -ne 0) { throw "Request failed: $Method $Uri" }
  return ($raw -join "`n") | ConvertFrom-Json
}

function Invoke-ApiText([string]$Uri) {
  $raw = & curl.exe --fail-with-body --silent --show-error --max-time 15 $Uri
  if ($LASTEXITCODE -ne 0) { throw "Request failed: GET $Uri" }
  return $raw -join "`n"
}

$checks = @(
  @{ Name = "Frontend"; Url = "$BaseUrl/" },
  @{ Name = "API health through frontend"; Url = "$BaseUrl/api/health" },
  @{ Name = "API capabilities through frontend"; Url = "$BaseUrl/api/capabilities" },
  @{ Name = "Corpus stats through frontend"; Url = "$BaseUrl/api/stats" },
  @{ Name = "Indexed documents through frontend"; Url = "$BaseUrl/api/documents" }
)

foreach ($check in $checks) {
  $response = Invoke-ApiText $check.Url
  if ($check.Name -eq "Frontend" -and $response -notmatch "HYBRID SEARCH") { throw "Frontend page did not contain the expected application title" }
  Write-Output "PASS: $($check.Name)"
}

$health = Invoke-ApiJson "$BaseUrl/api/health"
if ($health.status -ne "ok" -or [string]::IsNullOrWhiteSpace($health.version)) {
  throw "Health smoke check returned an invalid API version"
}
Write-Output "PASS: health returned API version $($health.version)"

$search = Invoke-ApiJson "$BaseUrl/api/search" "POST" (@{ query = "payment error P-104"; mode = "bm25"; limit = 5 } | ConvertTo-Json -Compress)
if ($search.results.Count -lt 1 -or $search.results[0].passage.document_id -ne "support-002") {
  throw "BM25 smoke search did not return support-002 first"
}
Write-Output "PASS: BM25 search returned support-002 first ($($search.latency_ms.ToString('0.0')) ms)"

$document = Invoke-ApiJson "$BaseUrl/api/documents/support-002"
if ($document.document_id -ne "support-002" -or [string]::IsNullOrWhiteSpace($document.text)) {
  throw "Document detail smoke check returned incomplete support-002 data"
}
Write-Output "PASS: document detail returned support-002 content"

if ($RequireSemantic) {
  $capabilities = Invoke-ApiJson "$BaseUrl/api/capabilities"
  foreach ($mode in @("vector", "hybrid", "reranked")) {
    if (-not $capabilities.$mode) { throw "Semantic mode '$mode' is not available" }
    $semanticSearch = Invoke-ApiJson "$BaseUrl/api/search" "POST" (@{ query = "payment error P-104"; mode = $mode; limit = 5 } | ConvertTo-Json -Compress)
    if ($semanticSearch.results.Count -lt 1 -or $semanticSearch.results[0].passage.document_id -ne "support-002") { throw "$mode smoke search did not return support-002 first" }
    Write-Output "PASS: $mode search returned support-002 first ($($semanticSearch.latency_ms.ToString('0.0')) ms)"
  }
}

$evaluation = Invoke-ApiJson "$BaseUrl/api/evaluation/run" "POST" (@{ mode = "bm25"; limit = 5 } | ConvertTo-Json -Compress)
if ($evaluation.query_count -lt 1 -or $evaluation.recall_at_k -lt 0 -or $evaluation.mrr -lt 0 -or $evaluation.p95_latency_ms -lt 0) {
  throw "BM25 evaluation smoke check returned invalid metrics"
}
Write-Output "PASS: BM25 evaluation returned $($evaluation.query_count) queries (Recall@5 $($evaluation.recall_at_k.ToString('0.00')), MRR $($evaluation.mrr.ToString('0.00')))"

$comparison = Invoke-ApiJson "$BaseUrl/api/evaluation/compare" "POST" (@{ limit = 5 } | ConvertTo-Json -Compress)
if ($comparison.results.Count -lt 1 -or -not ($comparison.results.mode -contains "bm25")) {
  throw "Strategy comparison smoke check did not return BM25"
}
Write-Output "PASS: strategy comparison returned $($comparison.results.Count) available mode(s)"

Write-Output "Smoke checks passed."
