$env:PLATFORM="windows-host"; $env:DB_DRIVER="sqlite"; $env:APP_PORT="5050"
$p = Start-Process -FilePath "C:\Users\86158\Desktop\cloud-compute\.winvenv2\Scripts\python.exe" -ArgumentList "src\app.py" -WorkingDirectory "C:\Users\86158\Desktop\cloud-compute\zip_extract\【学号】_【姓名】_云原生实验" -PassThru
Start-Sleep -Seconds 4
Get-CimInstance Win32_Process -Filter "Name='python.exe'" | ForEach-Object {
  $ws = (Get-Process -Id $_.ProcessId -ErrorAction SilentlyContinue).WorkingSet64
  "PID {0,-6} PPID {1,-6} WS {2,7:N1} MB  {2}  {3}" -f $_.ProcessId, $_.ParentProcessId, ($ws/1MB), $_.CommandLine.Substring(0, [Math]::Min(90, $_.CommandLine.Length))
}
Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue
