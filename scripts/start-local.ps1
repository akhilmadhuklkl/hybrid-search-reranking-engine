param([int]$BackendPort = 8015, [int]$FrontendPort = 3005, [switch]$Semantic)
$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$backendPath = Join-Path $repoRoot "backend"
$frontendPath = Join-Path $repoRoot "frontend"
$pythonPath = Join-Path $backendPath ".venv\Scripts\python.exe"
$cachePath = Join-Path $repoRoot ".hf-cache"
$logPath = Join-Path $repoRoot ".local-logs"
New-Item -ItemType Directory -Force -Path $logPath | Out-Null

if (-not (Test-Path $pythonPath)) {
  throw "Backend virtual environment not found. Run: cd backend; python -m venv .venv; .\.venv\Scripts\python.exe -m pip install -e ."
}
& $pythonPath -c "import fastapi, uvicorn" 2>$null
if ($LASTEXITCODE -ne 0) {
  throw "Backend dependencies are incomplete. Run: cd backend; .\.venv\Scripts\python.exe -m pip install -e ."
}
if ($Semantic) {
  & $pythonPath -c "import sentence_transformers, transformers" 2>$null
  if ($LASTEXITCODE -ne 0) {
    throw "Semantic dependencies are missing. Run: .\scripts\setup-local.ps1 -Semantic"
  }
}
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
  throw "npm was not found. Install Node.js, reopen PowerShell, and run this script again."
}
if (-not (Test-Path (Join-Path $frontendPath "node_modules"))) {
  throw "Frontend dependencies are not installed. Run: cd frontend; npm install"
}
if ($BackendPort -eq $FrontendPort) {
  throw "Backend and frontend ports must be different. Received $BackendPort for both services."
}

foreach ($portCheck in @(@{ Name = "backend"; Port = $BackendPort }, @{ Name = "frontend"; Port = $FrontendPort })) {
  $listener = Get-NetTCPConnection -LocalPort $portCheck.Port -State Listen -ErrorAction SilentlyContinue
  if ($listener) {
    $owners = ($listener | Select-Object -ExpandProperty OwningProcess -Unique) -join ", "
    $ownerHint = if ($owners) { " Process ID(s): $owners." } else { "" }
    throw "The $($portCheck.Name) port $($portCheck.Port) is already in use.$ownerHint Stop only that project process or run with different ports, for example: .\scripts\start-local.ps1 -BackendPort 8016 -FrontendPort 3006"
  }
}

$semanticPrefix = if ($Semantic) { "`$env:ENABLE_AI_MODELS='true'; `$env:QDRANT_URL=':memory:'; `$env:HF_HOME='$cachePath'; `$env:HF_HUB_OFFLINE='true'; " } else { "" }
$backendLog = Join-Path $logPath "backend-$BackendPort.log"
$frontendLog = Join-Path $logPath "frontend-$FrontendPort.log"
$backendCommand = "Set-Location '$backendPath'; Set-Content -Path '$backendLog' -Value 'Starting backend on port $BackendPort'; $semanticPrefix& '$pythonPath' -m uvicorn app.main:app --host 127.0.0.1 --port $BackendPort 2>&1 | Tee-Object -FilePath '$backendLog' -Append; exit `$LASTEXITCODE"
$frontendCommand = "Set-Location '$frontendPath'; Set-Content -Path '$frontendLog' -Value 'Starting frontend on port $FrontendPort'; `$env:NEXT_PUBLIC_API_URL='http://127.0.0.1:$BackendPort'; `$env:INTERNAL_API_URL='http://127.0.0.1:$BackendPort'; `$env:NEXT_DIST_DIR='.next-$FrontendPort'; `$env:PORT='$FrontendPort'; npm.cmd run dev 2>&1 | Tee-Object -FilePath '$frontendLog' -Append; exit `$LASTEXITCODE"

Start-Process powershell.exe -WorkingDirectory $backendPath -ArgumentList "-NoExit", "-Command", $backendCommand
Start-Process powershell.exe -WorkingDirectory $frontendPath -ArgumentList "-NoExit", "-Command", $frontendCommand

Write-Output "Backend: http://127.0.0.1:$BackendPort"
Write-Output "Frontend: http://localhost:$FrontendPort"
Write-Output "Profile: $(if ($Semantic) { 'semantic (CPU + in-memory Qdrant)' } else { 'BM25' })"
