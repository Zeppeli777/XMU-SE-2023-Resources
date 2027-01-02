# 云原生留言板 —— 《云计算技术》作业四配套工程

同一个 Flask 留言板应用在四个技术层次上的消融对比实验工程：
**L0 宿主机直跑 → L1 Lima/vz 虚拟机（Ubuntu 24.04 ARM64）→ L2 Docker 容器 → L3 minikube Kubernetes**。

应用接口：`GET /`（页面）、`GET/POST /api/messages`、`GET /api/whoami`（返回实例标识，用于观察多副本分发）、`GET /api/healthz`（真实查询数据库的健康检查）。
存储双驱动：`DB_DRIVER=sqlite`（L0/L1 直跑）或 `DB_DRIVER=mysql`（L2/L3），配置全部经环境变量注入，镜像内无硬编码。

## 目录结构

```
src/          Flask 应用（app.py、templates/、requirements.txt）
docker/       Dockerfile 与 docker-compose.yml（web + mysql 双容器）
k8s/          全部 K8s 清单（Namespace/ConfigMap/Secret/StatefulSet/Deployment/Service/Ingress/PDB）
scripts/      各层实验脚本（capture/ 为 Mac 实验采集脚本，windows_verify/ 为 Windows 补充验证脚本）
screenshots/  实验截图，按验证项分目录（含 Windows补充验证/）
report.docx   实验报告
```
## 复现步骤

### 0. 前置（国内网络）
- pip 走清华源：`pip install -i https://pypi.tuna.tsinghua.edu.cn/simple flask pymysql`
- Docker Hub 加速：OrbStack 在 `~/.orbstack/config/docker.json` 配 `registry-mirrors`（Docker Desktop 在 daemon.json 配）
- K8s 集群镜像走阿里云：`registry.cn-hangzhou.aliyuncs.com/google_containers`

### L0 宿主机直跑
```bash
python3 -m venv .venv && ./.venv/bin/pip install flask pymysql
APP_PORT=5050 PLATFORM=host DB_DRIVER=sqlite python3 src/app.py   # 5000 被 macOS AirPlay 占用
```

### L2 Docker
```bash
docker build -f docker/Dockerfile -t messageboard:1.0 .
docker compose -f docker/docker-compose.yml up -d --wait   # 访问 http://localhost:8080
```

### L3 Kubernetes（minikube）
```bash
minikube start --driver=docker --binary-mirror=https://dl.k8s.io \
  --image-repository=registry.cn-hangzhou.aliyuncs.com/google_containers \
  --kubernetes-version=v1.33.0 --cpus=4 --memory=6gb
minikube image load messageboard:1.0 mysql:8.0     # 避免集群内访问 Docker Hub
minikube addons enable ingress                      # 国内源下的修复见 scripts/fix_ingress_addon.sh
kubectl apply -f k8s/
kubectl -n messageboard patch svc messageboard -p '{"spec":{"type":"NodePort"}}'
# 访问 http://$(minikube ip):<nodePort>
# 自愈：kubectl -n messageboard delete pod -l tier=web
# 伸缩：kubectl -n messageboard scale deploy messageboard --replicas=4
```

### L1 虚拟机（Lima）
```bash
limactl start --name=ablation-vm --tty=false --cpus=2 --memory=4 template://ubuntu-24.04
limactl copy src ablation-vm:~/
limactl shell ablation-vm   # 虚拟机内：apt install python3-venv → venv → pip → APP_PORT=5065 PLATFORM=vm DB_DRIVER=sqlite python3 app.py
```

### 跨平台补充验证（Windows 11 + WSL2，报告 5.4 节）

为验证同一工程文件的可移植性，在 Windows 11 家庭版（x64）上未改动任何代码与配置复跑：
- 宿主机直跑：`scripts/windows_verify/` 之外直接运行 `PLATFORM=windows-host DB_DRIVER=sqlite APP_PORT=5050 .venv/Scripts/python.exe src/app.py`
- WSL2 Ubuntu 24.04 内直跑：`scripts/windows_verify/wsl2_demo.sh`（apt 装 python3-venv → venv → pip → 三轮计时）
- Docker Desktop 构建与编排：`scripts/windows_verify/win_docker_demo.sh`（amd64 构建、单容器、compose 双容器；基础镜像需经国内源拉取：`docker pull docker.m.daocloud.io/library/python:3.12-slim`）
- WSL2 内独立 Docker Engine 对照：`scripts/windows_verify/wsl_docker_demo.sh`

实测数据与真实截图见报告 5.4 节与 `screenshots/Windows补充验证/`。

## 说明

- `scripts/` 内脚本为实验时实际执行的采集脚本；`screenshots/` 内全部为实验终端的真实截图——`容器化/`、`K8s部署/`、`弹性伸缩与自愈/`、`Ingress与配置/`、`消融对比/` 为 macOS 终端截图，`Windows补充验证/` 为 Windows 11 + WSL2 补充验证时截取的真实终端窗口。
- ingress / metrics-server 插件在国内镜像源下会遇到 digest 不匹配问题，修复流程见 `scripts/fix_ingress_addon.sh` 与报告"问题与分析"章节。
- Windows 环境下 Docker Hub 直连不稳定，基础镜像可经国内公共镜像源拉取（如 `docker.m.daocloud.io`），K8s 镜像走阿里云 google_containers 仓库。
