#!/bin/bash
# 截图素材：L1 虚拟机（Lima/vz Ubuntu 24.04）冷启动 + 应用部署 + 隔离性视图
set -x
limactl start ablation-vm >/dev/null 2>&1
limactl shell ablation-vm -- bash -c '
cd ~/src
export PLATFORM=vm DB_DRIVER=sqlite APP_GREETING="Hello from Ubuntu VM!" APP_PORT=5065
(./.venv/bin/python app.py > vm_app.log 2>&1 &)
sleep 2
curl -s http://127.0.0.1:5065/api/whoami | python3 -m json.tool
curl -s -X POST http://127.0.0.1:5065/api/messages -H "Content-Type: application/json" \
  -d "{\"author\":\"【姓名】\",\"content\":\"Ubuntu 虚拟机里的留言（L1）\"}"
echo
echo "VM 内进程数: $(ps aux | wc -l)  网卡数: $(ip -o link show | wc -l)  内核: $(uname -sr)"
'
