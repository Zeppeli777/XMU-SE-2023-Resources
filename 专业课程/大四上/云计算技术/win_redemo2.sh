#!/bin/bash
# 重拍：单容器（计时+stats）与 compose（计时+ps），替换被遮挡竞态污染的两张图
PROJ=/c/Users/86158/Desktop/cloud-compute/zip_extract/【学号】_【姓名】_云原生实验
MARK=/c/Users/86158/AppData/Local/Temp/mbcaps
mkdir -p "$MARK"
cap() { sleep 2; touch "$MARK/$1.now"; while [ -e "$MARK/$1.now" ]; do sleep 0.2; done; }
cd "$PROJ"

echo "== A. 单容器直跑（计时 + 接口 + stats） =="
docker rm -f mb-single >/dev/null 2>&1
START=$(python -c 'import time;print(time.time())')
docker run -d --name mb-single -p 5060:5000 \
  -e PLATFORM=docker -e APP_GREETING="Hello from Docker Desktop on Windows!" \
  messageboard:1.0 >/dev/null
until curl -sf http://127.0.0.1:5060/api/healthz >/dev/null 2>&1; do sleep 0.05; done
END=$(python -c 'import time;print(time.time())')
python -c "print(f'单容器启动到可服务: {$END-$START:.2f}s（含 docker run CLI 开销）')"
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
echo "== B. docker-compose 双容器（计时 + 状态） =="
docker compose -f docker/docker-compose.yml down -v >/dev/null 2>&1
START=$(python -c 'import time;print(time.time())')
docker compose -f docker/docker-compose.yml up -d --wait
END=$(python -c 'import time;print(time.time())')
python -c "print(f'compose 从零到全部 healthy: {$END-$START:.1f}s（含 MySQL 初始化）')"
docker compose -f docker/docker-compose.yml ps
cap d4_compose
docker compose -f docker/docker-compose.yml down -v >/dev/null 2>&1
echo REDEMO2_DONE
