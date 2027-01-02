#!/bin/bash
# L2 Docker 容器层：单容器（sqlite）启动计时 + docker-compose（mysql）容器间通信验证
cd "$(dirname "$0")/.."
echo "== L2-a 单容器直跑（docker run，sqlite 模式） =="
START=$(python3 -c 'import time;print(time.time())')
docker run -d --name mb-single -p 5060:5000 \
  -e PLATFORM=docker -e APP_GREETING="Hello from Docker!" \
  messageboard:1.0 >/dev/null
until curl -sf http://127.0.0.1:5060/api/healthz >/dev/null 2>&1; do sleep 0.05; done
END=$(python3 -c 'import time;print(time.time())')
python3 -c "print(f'容器启动到可服务: {$END-$START:.2f}s（含 docker run CLI 耗时）')"
echo "--- GET /api/whoami"
curl -s http://127.0.0.1:5060/api/whoami | python3 -m json.tool
echo "--- docker stats（单容器）"
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}" mb-single
docker rm -f mb-single >/dev/null

echo
echo "== L2-b docker-compose（web + mysql，验证容器间通信） =="
cd docker
START=$(python3 -c 'import time;print(time.time())')
docker compose up -d
docker compose up --wait 2>/dev/null || docker compose up -d --wait
until curl -sf http://127.0.0.1:8080/api/healthz >/dev/null 2>&1; do sleep 0.2; done
END=$(python3 -c 'import time;print(time.time())')
python3 -c "print(f'compose 从零到可服务: {$END-$START:.2f}s（含 mysql 初始化）')"
echo "--- 容器内通过服务名解析 mysql（容器间通信前提）"
docker compose exec -T web python -c "import socket;print('mysql 解析到:', socket.gethostbyname('mysql'))"
echo "--- GET /api/whoami"
curl -s http://127.0.0.1:8080/api/whoami | python3 -m json.tool
echo "--- POST 留言 → 写入 mysql"
curl -s -X POST http://127.0.0.1:8080/api/messages -H 'Content-Type: application/json' \
  -d '{"author":"【姓名】","content":"docker-compose 里写的留言，应落在 MySQL（L2）"}'
echo; echo "--- 从 mysql 容器内直接查表（跨容器持久化验证）"
docker compose exec -T mysql mysql -uroot -pmbs3cret messageboard \
  -e "SELECT id, author, content FROM messages;" 2>/dev/null
echo "--- docker stats（compose 全部容器）"
docker stats --no-stream --format "table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}" \
  $(docker compose ps -q | while read id; do docker inspect -f '{{.Name}}' $id | tr -d /; done | tr '\n' ' ')
