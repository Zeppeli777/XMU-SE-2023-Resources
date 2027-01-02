$env:PLATFORM="windows-host"; $env:DB_DRIVER="sqlite"; $env:APP_PORT="5050"
$p = Start-Process -FilePath "C:\Users\86158\Desktop\cloud-compute\.winvenv2\Scripts\python.exe" -ArgumentList "src\app.py" -WorkingDirectory "C:\Users\86158\Desktop\cloud-compute\zip_extract\【学号】_【姓名】_云原生实验" -PassThru -RedirectStandardOutput "$env:TEMP\l0.log" -RedirectStandardError "$env:TEMP\l0.err"
Start-Sleep -Seconds 3
try {
  while ($true) {
    try { Invoke-WebRequest -Uri "http://127.0.0.1:5050/api/healthz" -UseBasicParsing -TimeoutSec 1 | Out-Null; break } catch { Start-Sleep -Milliseconds 200 }
  }
  $proc = Get-Process -Id $p.Id
  "WorkingSet: {0:N1} MB   PrivateBytes: {1:N1} MB" -f ($proc.WorkingSet64/1MB), ($proc.PrivateMemorySize64/1MB)
} finally {
  Stop-Process -Id $p.Id -Force
}
