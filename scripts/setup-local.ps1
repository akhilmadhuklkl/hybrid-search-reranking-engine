param([switch]$Semantic)
$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$backendPath = Join-Path $repoRoot "backend"
$frontendPath = Join-Path $repoRoot "frontend"
$pythonPath = Join-Path $backendPath ".venv\Scripts\python.exe"

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
  throw "Python was not found. Install Python 3.13 or newer and reopen PowerShell."
}
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) {
  throw "npm was not found. Install Node.js 20 or newer and reopen PowerShell."
}

if (-not (Test-Path $pythonPath)) {
  Write-Output "Creating backend virtual environment..."
  python -m venv (Join-Path $backendPath ".venv")
}

Write-Output "Installing backend dependencies..."
& $pythonPath -m pip install --upgrade pip
if ($Semantic) {
  Write-Output "Installing optional semantic dependencies..."
  & $pythonPath -m pip install -e "$backendPath[semantic]"
} else {
  & $pythonPath -m pip install -e $backendPath
}
& $pythonPath -m pip install pytest ruff

Write-Output "Installing frontend dependencies..."
Push-Location $frontendPath
try { npm install } finally { Pop-Location }

Write-Output "Setup complete. Start the app with: .\scripts\start-local.ps1"
