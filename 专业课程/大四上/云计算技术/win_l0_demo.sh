#!/bin/bash
# 新拍：Windows 11 宿主机直跑三轮计时 + 进程内存（5.4 表格数据的截图背书）
PROJ=/c/Users/86158/Desktop/cloud-compute/zip_extract/【学号】_【姓名】_云原生实验
MARK=/c/Users/86158/AppData/Local/Temp/mbcaps
VENV=/c/Users/86158/Desktop/cloud-compute/.winvenv2/Scripts/python.exe
mkdir -p "$MARK"
cap() { sleep 2; touch "$MARK/$1.now"; while [ -e "$MARK/$1.now" ]; do sleep 0.2; done; }
cd "$PROJ"

echo "== Windows 11 宿主机直跑：三轮启动计时 + 进程内存 =="
echo "（Flask $(cat src/requirements.txt | head -1)，sqlite 模式，与 Mac L0 同一份代码）"
export DB_DRIVER=sqlite PLATFORM=windows-host APP_GREETING="Hello from Windows 11 host!" APP_PORT=5050
for i in 1 2 3; do
  rm -f src/messages.db
  START=$(python -c 'import time;print(time.time())')
  "$VENV" src/app.py > /dev/null 2>&1 &
  PID=$!
  until curl -sf http://127.0.0.1:5050/api/healthz >/dev/null 2>&1; do sleep 0.05; done
  END=$(python -c 'import time;print(time.time())')
  python -c "print(f'run$i 启动到可服务: {$END-$START:.2f}s')"
  if [ "$i" = "3" ]; then
    echo "--- GET /api/whoami（第三轮运行时）"
    curl -s http://127.0.0.1:5050/api/whoami; echo
    echo "--- 应用进程内存（Get-Process WorkingSet）"
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File \
      /c/Users/86158/Desktop/cloud-compute/mem_app.ps1
  fi
  taskkill //F //T //PID $PID >/dev/null 2>&1
  powershell.exe -NoProfile -ExecutionPolicy Bypass -File /c/Users/86158/Desktop/cloud-compute/kill_app.ps1 >/dev/null 2>&1
  wait $PID 2>/dev/null
done
rm -f src/messages.db
cap l0_timing
echo L0_DEMO_DONE
