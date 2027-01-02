#!/bin/bash
# WSL2 路径 C 正式版：apt 安装 venv（使用用户提供的 sudo 密码），三轮计时 + 隔离性视图
set -e
MARK=/mnt/c/Users/86158/AppData/Local/Temp/mbcaps
mkdir -p "$MARK"
cap() { touch "$MARK/$1.now"; while [ -e "$MARK/$1.now" ]; do sleep 0.2; done; }

echo "== 0. apt 安装 python3-venv =="
apt_install() {
  for i in 1 2 3 4 5 6; do
    echo 'ptk' | sudo -S apt-get -o DPkg::Lock::Timeout=60 install -y -qq "$@" >/dev/null 2>&1 && return 0
    echo 'ptk' | sudo -S pkill -f unattended-upgr 2>/dev/null
    sleep 5
  done
  return 1
}
echo 'ptk' | sudo -S apt-get update -qq
apt_install python3.12-venv && echo "python3-venv 安装完成"

rm -rf ~/mbwin; mkdir -p ~/mbwin
cp -r /mnt/c/Users/86158/Desktop/cloud-compute/zip_extract/【学号】_【姓名】_云原生实验/src ~/mbwin/src
cd ~/mbwin/src
python3 -m venv .venv
./.venv/bin/pip install -q -i https://pypi.tuna.tsinghua.edu.cn/simple flask pymysql
echo "venv + Flask $(./.venv/bin/python -c 'import flask;print(flask.__version__)') 就绪"

echo
echo "== 1. WSL2 隔离性视图（对比 Mac 宿主机 709 进程/22 网卡） =="
echo "内核: $(uname -sr)"
echo "进程数: $(ps aux --no-headers | wc -l)"
echo "网卡数: $(ip -o link show | wc -l)"
free -m | awk '/^Mem:/{print "WSL2 内存: 总计 "$2"MB, 可用 "$7"MB"}'
df -h / | awk 'NR==2{print "WSL2 根文件系统: 总 "$2", 已用 "$3}'
cap w1_iso

echo
echo "== 2. 应用启动计时（三轮，sqlite） =="
export DB_DRIVER=sqlite PLATFORM=wsl2 APP_GREETING="Hello from WSL2 Ubuntu!" APP_PORT=5050
for i in 1 2 3; do
  rm -f messages.db
  START=$(python3 -c 'import time;print(time.time())')
  ./.venv/bin/python app.py > /tmp/wsl_run$i.log 2>&1 &
  PID=$!
  until curl -sf http://127.0.0.1:5050/api/healthz >/dev/null 2>&1; do sleep 0.05; done
  END=$(python3 -c 'import time;print(time.time())')
  RSS=$(ps -o rss= -p $PID | awk '{printf "%.1fMB",$1/1024}')
  python3 -c "print(f'run$i 启动到可服务: {$END-$START:.2f}s  进程内存: $RSS')"
  echo "--- GET /api/whoami"
  curl -s http://127.0.0.1:5050/api/whoami; echo
  echo "--- POST /api/messages"
  curl -s -X POST http://127.0.0.1:5050/api/messages -H 'Content-Type: application/json' \
    -d '{"author":"【姓名】","content":"WSL2 Ubuntu 里的留言（路径C补充）"}'; echo
  echo "--- GET /api/messages"
  curl -s http://127.0.0.1:5050/api/messages; echo
  kill $PID 2>/dev/null || true
  wait $PID 2>/dev/null || true
done
rm -f messages.db
cap w2_app
echo WSL2_DEMO_DONE
