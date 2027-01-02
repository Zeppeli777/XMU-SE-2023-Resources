#!/bin/bash
# 补拍：WSL 内 Docker 容器运行（镜像已在 WSL 内构建好）
MARK=/mnt/c/Users/86158/AppData/Local/Temp/mbcaps
mkdir -p "$MARK"
cap() { touch "$MARK/$1.now"; while [ -e "$MARK/$1.now" ]; do sleep 0.2; done; }
cd ~/mbwin

echo "== WSL2 Ubuntu 内运行留言板容器（Docker Engine 29.1.3，独立于 Docker Desktop） =="
echo 'ptk' | sudo -S docker images messageboard:1.0
echo 'ptk' | sudo -S docker run -d --name mb-wsl -p 5061:5000 \
  -e PLATFORM=wsl2-docker -e APP_GREETING="Hello from Docker inside WSL2!" \
  messageboard:1.0
sleep 2
echo "--- GET /api/whoami"
curl -s http://127.0.0.1:5061/api/whoami; echo
echo "--- POST /api/messages"
curl -s -X POST http://127.0.0.1:5061/api/messages -H 'Content-Type: application/json' \
  -d '{"author":"【姓名】","content":"WSL2 内 Docker 容器的留言（选项C）"}'; echo
echo "--- GET /api/messages"
curl -s http://127.0.0.1:5061/api/messages; echo
echo "--- docker stats（WSL 内容器）"
echo 'ptk' | sudo -S docker stats --no-stream mb-wsl
cap c2_run
sleep 2
echo 'ptk' | sudo -S docker rm -f mb-wsl >/dev/null
echo WSL_DOCKER_REDEMO_DONE
