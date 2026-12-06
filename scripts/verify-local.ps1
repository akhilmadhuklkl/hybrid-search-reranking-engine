param([switch]$RunSmokeTest, [switch]$RequireSemantic, [string]$BaseUrl = "http://localhost:3005")
$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$backendPath = Join-Path $repoRoot "backend"
$frontendPath = Join-Path $repoRoot "frontend"
$pythonPath = Join-Path $backendPath ".venv\Scripts\python.exe"

if (-not (Test-Path $pythonPath)) {
  throw "Backend virtual environment not found. Run: cd backend; python -m venv .venv"
}

Write-Output "Running backend tests..."
& $pythonPath -m pytest -q (Join-Path $backendPath "tests")
if ($LASTEXITCODE -ne 0) { throw "Backend tests failed." }

Push-Location $frontendPath
try {
  Write-Output "Running frontend lint..."
  npm run lint
  if ($LASTEXITCODE -ne 0) { throw "Frontend lint failed." }
  Write-Output "Running frontend production build..."
  npm run build
  if ($LASTEXITCODE -ne 0) { throw "Frontend build failed." }
} finally { Pop-Location }

if ($RunSmokeTest) {
  Write-Output "Running application smoke test..."
  $smokeArgs = @{ BaseUrl = $BaseUrl }
  if ($RequireSemantic) { $smokeArgs.RequireSemantic = $true }
  & (Join-Path $PSScriptRoot "smoke-test.ps1") @smokeArgs
}

Write-Output "Local verification passed."
