param(
  [int]$Port = 19300
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $PSScriptRoot
$backendDir = Join-Path $projectRoot "backend"
$configPath = Join-Path $backendDir "configs\\llm.local.json"

Push-Location $backendDir
try {
  $listener = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($listener) {
    $process = Get-Process -Id $listener.OwningProcess -ErrorAction SilentlyContinue
    $name = if ($process) { $process.ProcessName } else { "unknown" }
    throw "Port $Port is already used by PID $($listener.OwningProcess) ($name). Stop it with 'Stop-Process -Id $($listener.OwningProcess)' or run this script with '-Port <another-port>'."
  }

  if (-not (Test-Path -LiteralPath $configPath)) {
    $examplePath = Join-Path $backendDir "configs\\llm.example.json"
    if (Test-Path -LiteralPath $examplePath) {
      Copy-Item -LiteralPath $examplePath -Destination $configPath
      Write-Host "Created $configPath from example template. Fill in your real API key before production use." -ForegroundColor Yellow
    }
  }

  $httpAddress = ":$Port"
  go run ./cmd/workflowd -http $httpAddress -llm-config $configPath
}
finally {
  Pop-Location
}
