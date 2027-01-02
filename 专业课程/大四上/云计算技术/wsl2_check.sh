#!/bin/bash
# WSL2 路径 C 补充实验：在 WSL2 Ubuntu 内以 sqlite 直跑留言板（免 venv，--user 安装）
set -e
cd ~/mbwin/src
echo "== WSL2 隔离性视图 =="
echo "内核: $(uname -sr)"
echo "进程数: $(ps aux --no-headers | wc -l)"
echo "网卡数: $(ip -o link show | wc -l)"
free -m | awk '/^Mem:/{print "WSL2 内存: 总计 "$2"MB, 可用 "$7"MB"}'
echo "== 应用启动计时（三轮） =="
export DB_DRIVER=sqlite PLATFORM=wsl2 APP_GREETING="Hello from WSL2 Ubuntu!" APP_PORT=5050
export PATH="$HOME/.local/bin:$PATH"
for i in 1 2 3; do
  rm -f messages.db
  START=$(python3 -c 'import time; print(time.time())')
  python3 app.py > /tmp/wsl_run$i.log 2>&1 &
  PID=$!
  until curl -sf http://127.0.0.1:5050/api/healthz > /dev/null 2>&1; do sleep 0.05; done
  END=$(python3 -c 'import time; print(time.time())')
  RSS=$(ps -o rss= -p $PID | awk '{printf "%.1fMB", $1/1024}')
  python3 -c "print(f'run$i 启动到可服务: {$END-$START:.2f}s  进程内存: $RSS')"
  curl -s http://127.0.0.1:5050/api/whoami; echo
  curl -s -X POST http://127.0.0.1:5050/api/messages -H 'Content-Type: application/json' \
    -d '{"author":"【姓名】","content":"WSL2 Ubuntu 里的留言（路径C补充）"}' ; echo
  curl -s http://127.0.0.1:5050/api/messages; echo
  kill $PID 2>/dev/null; wait $PID 2>/dev/null
done
rm -f messages.db
