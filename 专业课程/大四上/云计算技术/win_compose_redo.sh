#!/bin/bash
# 补拍：compose 接口验证 + 容器间通信 + 资源占用（清屏后集中展示）
PROJ=/c/Users/86158/Desktop/cloud-compute/zip_extract/【学号】_【姓名】_云原生实验
MARK=/c/Users/86158/AppData/Local/Temp/mbcaps
mkdir -p "$MARK"
cap() { touch "$MARK/$1.now"; while [ -e "$MARK/$1.now" ]; do sleep 0.2; done; }
cd "$PROJ"

docker compose -f docker/docker-compose.yml up -d --wait >/dev/null 2>&1
echo "compose 已就绪（web + mysql）"
sleep 2
echo "== docker-compose 双容器状态（web + mysql，YAML 与 Mac 实验同一份） =="
docker compose -f docker/docker-compose.yml ps
cap d4_compose
sleep 1
clear
echo "== compose 双容器运行接口验证（Windows amd64） =="
echo "--- GET /api/whoami（PLATFORM 应为 docker-compose）"
curl -s http://127.0.0.1:8080/api/whoami; echo
echo "--- web 容器内通过服务名解析 mysql（容器间通信）"
docker compose -f docker/docker-compose.yml exec -T web python -c \
  "import socket;print('mysql 解析到:', socket.gethostbyname('mysql'))"
echo "--- POST 留言 → 写入 MySQL"
curl -s -X POST http://127.0.0.1:8080/api/messages -H 'Content-Type: application/json' \
  -d '{"author":"【姓名】","content":"Windows compose 留言（L2，落在 MySQL）"}'; echo
echo "--- 从 mysql 容器内直接查表（跨容器持久化，中文正常）"
docker compose -f docker/docker-compose.yml exec -T mysql mysql --default-character-set=utf8mb4 \
  -uroot -pmbs3cret messageboard -e "SELECT id, author, content FROM messages;" 2>/dev/null
echo "--- docker stats（全部容器）"
docker stats --no-stream
cap d5_comm
sleep 2
docker compose -f docker/docker-compose.yml down -v >/dev/null 2>&1
echo REDEMO_DONE
