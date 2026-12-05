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

Write-Output "Smoke checks passed."
