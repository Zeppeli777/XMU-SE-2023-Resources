#!/bin/bash
# L1 虚拟机层（Lima/QEMU-vz, Ubuntu 24.04 ARM64）：
# 创建+镜像下载计时、二次冷启动计时、虚拟机资源占用、应用部署与隔离性视图
cd "$(dirname "$0")/.."
exec > >(tee -a logs/l1_vm_run.txt) 2>&1

echo "== L1-a 创建 Ubuntu 24.04 ARM64 虚拟机（Lima 2.2.0，2C/4GB/20GB） =="
START=$(python3 -c 'import time;print(time.time())')
limactl start --name=ablation-vm --tty=false --cpus=2 --memory=4 --disk=20 \
  template://ubuntu-24.04 2>&1 | tail -3
END=$(python3 -c 'import time;print(time.time())')
python3 -c "print(f'虚拟机创建+首次启动（含系统镜像下载与解包）: {$END-$START:.0f}s')"

echo
echo "== L1-b 二次冷启动计时（排除镜像下载因素） =="
limactl stop ablation-vm >/dev/null 2>&1
START=$(python3 -c 'import time;print(time.time())')
limactl start ablation-vm >/dev/null 2>&1
until limactl shell ablation-vm -- true 2>/dev/null; do sleep 1; done
END=$(python3 -c 'import time;print(time.time())')
python3 -c "print(f'虚拟机冷启动到可登录: {$END-$START:.0f}s')"

echo
echo "== L1-c 虚拟机自身的资源占用（宿主机视角） =="
limactl ls
ps aux | grep -E 'lima|vz' | grep -v grep | awk '{printf "%-30s RSS=%.0fMB CPU=%s%%\n", substr($11,1,30), $6/1024, $3}' | sort -u

echo
echo "== L1-d 虚拟机内部部署留言板（sqlite 直跑，PLATFORM=vm） =="
limactl copy src ablation-vm:/home/pank.linux/ 2>/dev/null || limactl copy src ablation-vm:~/ 
limactl shell ablation-vm -- bash -c '
sudo apt-get update -qq 2>&1 | tail -1
sudo apt-get install -y -qq python3-venv >/dev/null 2>&1 && echo "apt 安装 python3-venv 完成"
cd ~/src && python3 -m venv .venv
./.venv/bin/pip install -q -i https://pypi.tuna.tsinghua.edu.cn/simple flask pymysql 2>&1 | tail -1
echo "venv + flask 安装完成"
START=$(python3 -c "import time;print(time.time())")
export PLATFORM=vm DB_DRIVER=sqlite APP_GREETING="Hello from Ubuntu VM!" APP_PORT=5065
nohup ./.venv/bin/python app.py > vm_app.log 2>&1 &
until curl -sf http://127.0.0.1:5065/api/healthz >/dev/null 2>&1; do sleep 0.05; done
END=$(python3 -c "import time;print(time.time())")
python3 -c "print(f\"VM 内应用启动到可服务: {$END-$START:.2f}s\")"
echo "--- VM 内 GET /api/whoami"
curl -s http://127.0.0.1:5065/api/whoami | python3 -m json.tool
echo "--- VM 内 POST 一条留言"
curl -s -X POST http://127.0.0.1:5065/api/messages -H "Content-Type: application/json" \
  -d "{\"author\":\"【姓名】\",\"content\":\"Ubuntu 虚拟机里的留言（L1）\"}"
echo'

echo
echo "== L1-e 宿主机直接访问虚拟机内服务（Lima 自动端口转发 5065） =="
curl -s http://127.0.0.1:5065/api/whoami | python3 -m json.tool

echo
echo "== L1-f 虚拟机的隔离性视图（对比宿主机 709 个进程/22 个网卡） =="
limactl shell ablation-vm -- bash -c '
echo "进程数: $(ps aux | wc -l)"
echo "根目录: $(ls / | tr "\n" " ")"
echo "网卡数: $(ip -o link show | wc -l)"
echo "主机名: $(hostname)   内核: $(uname -sr)"
echo "内存/磁盘: $(free -h | awk "/Mem/{print \$2}") / $(df -h / | awk "NR==2{print \$2}")"
'
