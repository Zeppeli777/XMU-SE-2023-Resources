#!/bin/bash
# Windows Docker Desktop 验证演示（在可见 mintty 窗口中运行，配合 win_capture.ps1 真实截图）
PROJ=/c/Users/86158/Desktop/cloud-compute/zip_extract/【学号】_【姓名】_云原生实验
MARK=/c/Users/86158/AppData/Local/Temp/mbcaps
mkdir -p "$MARK"
cap() { touch "$MARK/$1.now"; while [ -e "$MARK/$1.now" ]; do sleep 0.2; done; }
cd "$PROJ"

echo "== 1. Docker Desktop 引擎信息 =="
docker version --format 'Client {{.Client.Version}} / Server {{.Server.Version}}'
docker info --format 'OS={{.OperatingSystem}}  Arch={{.Architecture}}  存储驱动={{.Driver}}'
cap d1_engine

echo
echo "== 2. 构建镜像（Windows amd64，Dockerfile 与 Mac 实验同一份） =="
START=$(python -c 'import time;print(time.time())')
docker build -f docker/Dockerfile -t messageboard:1.0 .
END=$(python -c 'import time;print(time.time())')
python -c "print(f'构建耗时: {$END-$START:.1f}s')"
docker images messageboard:1.0
cap d2_build

echo
echo "== 3. 单容器直跑（sqlite 模式） =="
docker run -d --name mb-single -p 5060:5000 \
  -e PLATFORM=windows-docker -e APP_GREETING="Hello from Docker Desktop on Windows!" \
  messageboard:1.0
sleep 2
echo "--- GET /api/whoami"
curl -s http://127.0.0.1:5060/api/whoami; echo
echo "--- POST /api/messages"
curl -s -X POST http://127.0.0.1:5060/api/messages -H 'Content-Type: application/json' \
  -d '{"author":"【姓名】","content":"Windows Docker Desktop 单容器留言（L2）"}'; echo
echo "--- GET /api/messages"
curl -s http://127.0.0.1:5060/api/messages; echo
echo "--- docker stats（单容器）"
docker stats --no-stream mb-single
cap d3_single
docker rm -f mb-single >/dev/null

echo
echo "== 4. docker-compose（web + mysql 双容器，YAML 与 Mac 实验同一份） =="
START=$(python -c 'import time;print(time.time())')
docker compose -f docker/docker-compose.yml up -d --wait
END=$(python -c 'import time;print(time.time())')
python -c "print(f'compose 从零到全部 healthy: {$END-$START:.1f}s')"
docker compose -f docker/docker-compose.yml ps
cap d4_compose

echo
echo "== 5. 接口验证 + 容器间通信 + 资源占用 =="
echo "--- GET /api/whoami（PLATFORM 应为 docker-compose）"
curl -s http://127.0.0.1:8080/api/whoami; echo
echo "--- web 容器内通过服务名解析 mysql（容器间通信）"
docker compose -f docker/docker-compose.yml exec -T web python -c \
  "import socket;print('mysql 解析到:', socket.gethostbyname('mysql'))"
echo "--- POST 留言 → 写入 MySQL"
curl -s -X POST http://127.0.0.1:8080/api/messages -H 'Content-Type: application/json' \
  -d '{"author":"【姓名】","content":"Windows compose 留言（L2，落在 MySQL）"}'; echo
echo "--- 从 mysql 容器内直接查表（跨容器持久化）"
docker compose -f docker/docker-compose.yml exec -T mysql mysql --default-character-set=utf8mb4 \
  -uroot -pmbs3cret messageboard -e "SELECT id, author, content FROM messages;" 2>/dev/null
echo "--- docker stats（全部容器）"
docker stats --no-stream
cap d5_comm

echo
echo "== 清理 =="
docker compose -f docker/docker-compose.yml down -v
echo WINDOWS_DOCKER_DEMO_DONE
