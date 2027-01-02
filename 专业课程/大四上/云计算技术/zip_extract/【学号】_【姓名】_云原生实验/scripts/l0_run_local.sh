#!/bin/bash
# L0 宿主机直跑：sqlite 模式，三轮"从进程启动到可服务"计时 + 接口冒烟
cd "$(dirname "$0")/.."
source .venv/bin/activate
export PLATFORM=host DB_DRIVER=sqlite APP_GREETING="Hello from bare macOS host!" APP_PORT=5050
PORT=5050   # 5000 被 macOS AirPlay 接收器占用，宿主机路径改用 5050
echo "== L0 宿主机直跑（venv + sqlite） =="
for i in 1 2 3; do
  rm -f src/messages.db
  START=$(python3 -c 'import time;print(time.time())')
  python3 src/app.py >logs/l0_run$i.log 2>&1 &
  PID=$!
  until curl -sf http://127.0.0.1:$PORT/api/healthz >/dev/null 2>&1; do sleep 0.05; done
  END=$(python3 -c 'import time;print(time.time())')
  python3 -c "print(f'run$i 启动到可服务: {$END-$START:.2f}s')"
  ps -o rss=,pcpu= -p $PID | awk '{printf "run%d 进程资源: RSS=%.1fMB CPU=%s%%\n", '"$i"', $1/1024, $2}'
  echo "--- GET /api/whoami"
  curl -s http://127.0.0.1:$PORT/api/whoami | python3 -m json.tool
  echo "--- POST /api/messages"
  curl -s -X POST http://127.0.0.1:$PORT/api/messages -H 'Content-Type: application/json' \
    -d '{"author":"【姓名】","content":"宿主机直跑的第一条留言（L0）"}'
  echo; echo "--- GET /api/messages"
  curl -s http://127.0.0.1:$PORT/api/messages | python3 -m json.tool
  kill $PID 2>/dev/null; wait $PID 2>/dev/null
done
