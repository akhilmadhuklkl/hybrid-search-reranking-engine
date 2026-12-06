param([int]$BackendPort = 8015, [int]$FrontendPort = 3005)
$ErrorActionPreference = "Stop"

$ports = @($BackendPort, $FrontendPort) | Sort-Object -Unique
foreach ($port in $ports) {
  $listeners = @(Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)
  if (-not $listeners) {
    Write-Output "No listener found on port $port."
    continue
  }

  foreach ($processId in ($listeners | Select-Object -ExpandProperty OwningProcess -Unique)) {
    $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
    if ($process) {
      Write-Output "Stopping $($process.ProcessName) (PID $processId) on port $port..."
      Stop-Process -Id $processId -Force
    }
  }
}

Write-Output "Local project services stopped."
