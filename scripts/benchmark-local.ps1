param(
  [string]$BaseUrl = "http://localhost:3005",
  [int]$Limit = 5,
  [string]$OutputPath = ""
)
$ErrorActionPreference = "Stop"

function Invoke-ApiJson([string]$Uri, [string]$Method = "GET", [string]$Body = "") {
  $curlArgs = @("--fail-with-body", "--silent", "--show-error", "--max-time", "60", "--request", $Method, $Uri)
  if ($Body) { $curlArgs += @("--header", "Content-Type: application/json", "--data-raw", $Body) }
  $raw = & curl.exe @curlArgs
  if ($LASTEXITCODE -ne 0) { throw "Request failed: $Method $Uri" }
  return ($raw -join "`n") | ConvertFrom-Json
}

$comparison = Invoke-ApiJson "$BaseUrl/api/evaluation/compare" "POST" (@{ limit = $Limit } | ConvertTo-Json -Compress)
$rows = @($comparison.results | ForEach-Object {
  [pscustomobject]@{
    Mode = $_.mode
    Queries = $_.query_count
    RecallAt5 = [math]::Round([double]$_.recall_at_k, 3)
    MRR = [math]::Round([double]$_.mrr, 3)
    P95LatencyMs = [math]::Round([double]$_.p95_latency_ms, 1)
    RerankCostMs = [math]::Round([double]$_.rerank_cost_ms, 1)
  }
})

if (-not $rows) { throw "The API returned no evaluation results." }
$rows | Format-Table -AutoSize

if ($OutputPath) {
  $parent = Split-Path -Parent $OutputPath
  if ($parent) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
  $rows | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 -Path $OutputPath
  Write-Output "Saved benchmark results to $OutputPath"
}
