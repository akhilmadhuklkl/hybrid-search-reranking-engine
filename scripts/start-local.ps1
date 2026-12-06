param([int]$BackendPort = 8015, [int]$FrontendPort = 3005, [switch]$Semantic)
$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$backendPath = Join-Path $repoRoot "backend"
$frontendPath = Join-Path $repoRoot "frontend"
$pythonPath = Join-Path $backendPath ".venv\Scripts\python.exe"
$cachePath = Join-Path $repoRoot ".hf-cache"

if (-not (Test-Path $pythonPath)) {
  throw "Backend virtual environment not found. Run: cd backend; python -m venv .venv; .\.venv\Scripts\python.exe -m pip install -e ."
}
& $pythonPath -c "import fastapi, uvicorn" 2>$null
if ($LASTEXITCODE -ne 0) {
  throw "Backend dependencies are incomplete. Run: cd backend; .\.venv\Scripts\python.exe -m pip install -e ."
}
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
  throw "npm was not found. Install Node.js, reopen PowerShell, and run this script again."
}
if (-not (Test-Path (Join-Path $frontendPath "node_modules"))) {
  throw "Frontend dependencies are not installed. Run: cd frontend; npm install"
}

foreach ($portCheck in @(@{ Name = "backend"; Port = $BackendPort }, @{ Name = "frontend"; Port = $FrontendPort })) {
  $listener = Get-NetTCPConnection -LocalPort $portCheck.Port -State Listen -ErrorAction SilentlyContinue
  if ($listener) {
    throw "The $($portCheck.Name) port $($portCheck.Port) is already in use. Stop the existing service or run with different ports."
  }
}

$semanticPrefix = if ($Semantic) { "`$env:ENABLE_AI_MODELS='true'; `$env:QDRANT_URL=':memory:'; `$env:HF_HOME='$cachePath'; " } else { "" }
$backendCommand = "Set-Location '$backendPath'; $semanticPrefix& '$pythonPath' -m fastapi dev app/main.py --host 127.0.0.1 --port $BackendPort"
$frontendCommand = "Set-Location '$frontendPath'; `$env:NEXT_PUBLIC_API_URL='http://127.0.0.1:$BackendPort'; `$env:PORT='$FrontendPort'; npm run dev"

Start-Process powershell.exe -ArgumentList "-NoExit", "-Command", $backendCommand
Start-Process powershell.exe -ArgumentList "-NoExit", "-Command", $frontendCommand

Write-Output "Backend: http://127.0.0.1:$BackendPort"
Write-Output "Frontend: http://localhost:$FrontendPort"
Write-Output "Profile: $(if ($Semantic) { 'semantic (CPU + in-memory Qdrant)' } else { 'BM25' })"
