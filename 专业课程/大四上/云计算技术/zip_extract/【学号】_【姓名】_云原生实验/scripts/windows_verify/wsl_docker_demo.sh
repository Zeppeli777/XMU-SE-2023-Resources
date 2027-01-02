#!/bin/bash
# 选项 C：WSL2 Ubuntu 内安装 Docker Engine 并运行留言板容器（对照 Docker Desktop 路径）
set -e
MARK=/mnt/c/Users/86158/AppData/Local/Temp/mbcaps
mkdir -p "$MARK"
cap() { touch "$MARK/$1.now"; while [ -e "$MARK/$1.now" ]; do sleep 0.2; done; }

echo "== 1. apt 安装 docker.io 并启动服务 =="
apt_install() {
  for i in 1 2 3 4 5 6; do
    echo 'ptk' | sudo -S apt-get -o DPkg::Lock::Timeout=60 install -y -qq "$@" >/dev/null 2>&1 && return 0
    echo 'ptk' | sudo -S pkill -f unattended-upgr 2>/dev/null
    sleep 5
  done
  return 1
}
echo 'ptk' | sudo -S apt-get update -qq
apt_install docker.io && echo "docker.io 安装完成"
echo 'ptk' | sudo -S service docker start
sleep 3
sudo docker version --format 'WSL 内 Docker Engine Server {{.Server.Version}}'
sudo docker info --format 'OS={{.OperatingSystem}} Arch={{.Architecture}} 存储驱动={{.Driver}}'
cap c1_engine

echo
echo "== 2. 在 WSL 内构建并运行留言板容器 =="
rm -rf ~/mbwin; mkdir -p ~/mbwin
cp -r /mnt/c/Users/86158/Desktop/cloud-compute/zip_extract/【学号】_【姓名】_云原生实验/src ~/mbwin/src
cp -r /mnt/c/Users/86158/Desktop/cloud-compute/zip_extract/【学号】_【姓名】_云原生实验/docker ~/mbwin/docker
cd ~/mbwin
echo "--- 基础镜像经国内镜像源拉取（Docker Hub 直连不稳定）"
sudo docker pull docker.m.daocloud.io/library/python:3.12-slim >/dev/null 2>&1
sudo docker tag docker.m.daocloud.io/library/python:3.12-slim python:3.12-slim
START=$(python3 -c 'import time;print(time.time())')
sudo docker build -q -f docker/Dockerfile -t messageboard:1.0 . >/dev/null
END=$(python3 -c 'import time;print(time.time())')
python3 -c "print(f'WSL 内构建耗时: {$END-$START:.1f}s')"
sudo docker images messageboard:1.0
sudo docker run -d --name mb-wsl -p 5061:5000 \
  -e PLATFORM=wsl2-docker -e APP_GREETING="Hello from Docker inside WSL2!" \
  messageboard:1.0 >/dev/null
sleep 2
echo "--- GET /api/whoami"
curl -s http://127.0.0.1:5061/api/whoami; echo
echo "--- POST /api/messages"
curl -s -X POST http://127.0.0.1:5061/api/messages -H 'Content-Type: application/json' \
  -d '{"author":"【姓名】","content":"WSL2 内 Docker 容器的留言（选项C）"}'; echo
echo "--- docker stats"
sudo docker stats --no-stream mb-wsl
cap c2_run

echo
echo "== 清理 =="
sudo docker rm -f mb-wsl >/dev/null
echo WSL_DOCKER_DEMO_DONE
