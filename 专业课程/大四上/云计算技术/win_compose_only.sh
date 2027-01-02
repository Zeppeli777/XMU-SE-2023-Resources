#!/bin/bash
# 补拍：compose 计时 + ps（04 图；上次抓到锁屏）
PROJ=/c/Users/86158/Desktop/cloud-compute/zip_extract/【学号】_【姓名】_云原生实验
MARK=/c/Users/86158/AppData/Local/Temp/mbcaps
mkdir -p "$MARK"
cap() { sleep 2; touch "$MARK/$1.now"; while [ -e "$MARK/$1.now" ]; do sleep 0.2; done; }
cd "$PROJ"

echo "== docker-compose 双容器（计时 + 状态，YAML 与 Mac 实验同一份） =="
docker compose -f docker/docker-compose.yml down -v >/dev/null 2>&1
START=$(python -c 'import time;print(time.time())')
docker compose -f docker/docker-compose.yml up -d --wait
END=$(python -c 'import time;print(time.time())')
python -c "print(f'compose 从零到全部 healthy: {$END-$START:.1f}s（含 MySQL 初始化）')"
docker compose -f docker/docker-compose.yml ps
cap d4_compose
sleep 1
docker compose -f docker/docker-compose.yml down -v >/dev/null 2>&1
echo COMPOSE_REDEMO_DONE
