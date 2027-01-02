#!/bin/bash
# 截图素材：docker-compose 双容器编排与容器间通信
set -x
cd docker
docker compose down -v >/dev/null 2>&1
docker compose up -d --wait
sleep 1
docker compose exec -T web python -c "import socket;print('mysql 解析到:', socket.gethostbyname('mysql'))"
curl -s http://127.0.0.1:8080/api/whoami | python3 -m json.tool
curl -s -X POST http://127.0.0.1:8080/api/messages -H 'Content-Type: application/json' \
  -d '{"author":"【姓名】","content":"docker-compose 里写的留言，应落在 MySQL（L2）"}'
echo
docker compose exec -T mysql mysql --default-character-set=utf8mb4 -uroot -pmbs3cret messageboard \
  -e "SELECT id, author, content FROM messages;" 2>/dev/null
docker stats --no-stream $(docker compose ps -q)
