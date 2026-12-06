param([int]$BackendPort = 8015, [int]$FrontendPort = 3005)
$ErrorActionPreference = "Stop"

foreach ($service in @(@{ Name = "Backend"; Port = $BackendPort }, @{ Name = "Frontend"; Port = $FrontendPort })) {
  $listeners = @(Get-NetTCPConnection -LocalPort $service.Port -State Listen -ErrorAction SilentlyContinue)
  if (-not $listeners) {
    Write-Output "$($service.Name): offline on port $($service.Port)"
    continue
  }

  $owners = foreach ($processId in ($listeners | Select-Object -ExpandProperty OwningProcess -Unique)) {
    $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
    if ($process) { "$($process.ProcessName) (PID $processId)" } else { "PID $processId" }
  }
  Write-Output "$($service.Name): listening on port $($service.Port) - $($owners -join ', ')"
}
