param([int]$ParentPid = 0)
# 打印 app.py 进程的工作集（穿透 venv 重定向器，取真正跑应用的 python 进程）
$procs = Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
  Where-Object { $_.CommandLine -like '*app.py*' }
foreach ($p in $procs) {
  $ws = (Get-Process -Id $p.ProcessId -ErrorAction SilentlyContinue).WorkingSet64
  if ($ws) {
    "PID {0}  工作集: {1:N1} MB" -f $p.ProcessId, ($ws / 1MB)
  }
}
if (-not $procs) { "未找到 app.py 进程" }
