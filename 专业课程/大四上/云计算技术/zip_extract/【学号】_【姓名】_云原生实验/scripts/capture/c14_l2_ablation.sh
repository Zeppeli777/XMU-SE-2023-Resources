#!/bin/bash
# 截图素材：L2 容器层消融观测（独立执行）
set -x
docker run -d --name mb-ablation -p 5061:5000 -e PLATFORM=docker messageboard:1.0
sleep 1
curl -s http://127.0.0.1:5061/api/whoami | python3 -m json.tool
docker stats --no-stream mb-ablation
docker rm -f mb-ablation >/dev/null
