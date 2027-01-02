#!/bin/bash
# 截图素材：L0 宿主机直跑（venv + sqlite）
set -x
rm -f src/messages.db
PLATFORM=host DB_DRIVER=sqlite APP_PORT=5050 APP_GREETING="Hello from bare macOS host!" \
  ./.venv/bin/python src/app.py > /tmp/l0.log 2>&1 &
sleep 1.5
set +x
curl -s http://127.0.0.1:5050/api/whoami | python3 -m json.tool
curl -s -X POST http://127.0.0.1:5050/api/messages -H 'Content-Type: application/json' \
  -d '{"author":"【姓名】","content":"宿主机直跑的第一条留言（L0）"}'
echo
curl -s http://127.0.0.1:5050/api/messages | python3 -m json.tool
kill %1 2>/dev/null
