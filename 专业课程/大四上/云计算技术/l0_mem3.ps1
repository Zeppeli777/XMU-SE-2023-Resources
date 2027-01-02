$env:PLATFORM="windows-host"; $env:DB_DRIVER="sqlite"; $env:APP_PORT="5050"
$p = Start-Process -FilePath "C:\Users\86158\Desktop\cloud-compute\.winvenv2\Scripts\python.exe" -ArgumentList "src\app.py" -WorkingDirectory "C:\Users\86158\Desktop\cloud-compute\zip_extract\【学号】_【姓名】_云原生实验" -PassThru -RedirectStandardOutput "$env:TEMP\l0.log" -RedirectStandardError "$env:TEMP\l0.err"
$id = $p.Id
Start-Sleep -Seconds 4
$ok = $false
while ($true) {
  try { Invoke-WebRequest -Uri "http://127.0.0.1:5050/api/healthz" -UseBasicParsing -TimeoutSec 1 | Out-Null; $ok = $true; break } catch { Start-Sleep -Milliseconds 200 }
}
"healthz ok: $ok   pid: $id"
$proc = Get-Process -Id $id -ErrorAction SilentlyContinue
if ($proc) {
  "WorkingSet64 : {0:N1} MB" -f ($proc.WorkingSet64/1MB)
  "PrivateMemorySize64 : {0:N1} MB" -f ($proc.PrivateMemorySize64/1MB)
  "PagedMemorySize64 : {0:N1} MB" -f ($proc.PagedMemorySize64/1MB)
} else { "process $id already exited" }
"--- whoami: " + (Invoke-WebRequest -Uri "http://127.0.0.1:5050/api/whoami" -UseBasicParsing).Content
Stop-Process -Id $id -Force -ErrorAction SilentlyContinue
