#!/bin/bash
# 截图素材：L2 单容器运行（docker run + 接口验证 + 资源占用）
set -x
docker run -d --name mb-single -p 5060:5000 \
  -e PLATFORM=docker -e APP_GREETING="Hello from Docker!" messageboard:1.0
sleep 1
curl -s http://127.0.0.1:5060/api/whoami | python3 -m json.tool
docker stats --no-stream mb-single
docker rm -f mb-single >/dev/null
