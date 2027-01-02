#!/usr/bin/env python3
"""生成报告插图：K8s 应用架构图 + 消融分层图"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path

plt.rcParams["font.sans-serif"] = ["Hiragino Sans GB", "PingFang SC", "Arial Unicode MS"]
plt.rcParams["axes.unicode_minus"] = False

OUT = Path(__file__).resolve().parent.parent / "report_assets"
OUT.mkdir(exist_ok=True)

NAVY = "#1F4E79"
BLUE = "#4A90D9"
PALE = "#EEF5FB"
ORANGE = "#E8A87C"
GREEN = "#7FB77E"
GRAY = "#8A8F98"


def box(ax, x, y, w, h, label, sub=None, fc=PALE, ec=NAVY, fs=11, sub_fs=8.5, lw=1.2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc=fc, ec=ec, lw=lw))
    if sub:
        ax.text(x + w / 2, y + h * 0.66, label, ha="center", va="center", fontsize=fs,
                color="#1a1a1a", fontweight="bold")
        ax.text(x + w / 2, y + h * 0.28, sub, ha="center", va="center",
                fontsize=sub_fs, color="#555")
    else:
        ax.text(x + w / 2, y + h / 2, label, ha="center", va="center", fontsize=fs,
                color="#1a1a1a", fontweight="bold")


def arrow(ax, x1, y1, x2, y2, label=None, color=GRAY, lw=1.4, ls="-",
          lx=None, ly=None, fs=8.5):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=14, color=color, lw=lw, linestyle=ls))
    if label:
        ax.text(lx if lx is not None else (x1 + x2) / 2,
                ly if ly is not None else (y1 + y2) / 2 + 0.08,
                label, ha="center", fontsize=fs, color="#555")


# ---------- 图 1：K8s 部署拓扑 ----------
fig, ax = plt.subplots(figsize=(9.4, 6.4))
ax.set_xlim(0, 10); ax.set_ylim(0, 6.9); ax.axis("off")

box(ax, 0.3, 5.9, 2.0, 0.62, "用户浏览器", "curl / 页面", fc="#F2F2F2", ec=GRAY)
box(ax, 3.0, 5.9, 4.2, 0.62, "访问入口", "NodePort :31342 ｜ Ingress messageboard.local",
    fc="#F2F2F2", ec=GRAY)
arrow(ax, 2.32, 6.21, 2.98, 6.21)

ax.add_patch(FancyBboxPatch((0.35, 0.15), 9.3, 5.05,
                            boxstyle="round,pad=0.02,rounding_size=0.08",
                            fc="#FBFDFF", ec=NAVY, lw=1.4, linestyle="--"))
ax.text(5.0, 4.92, "Kubernetes 集群（minikube 单节点 · v1.33.0 · containerd）",
        ha="center", fontsize=10.5, color=NAVY, fontweight="bold")

arrow(ax, 5.1, 5.9, 5.1, 4.78, "kube-proxy 转发 / nginx 路由", lx=6.45, ly=5.32)

box(ax, 4.25, 4.05, 1.7, 0.7, "Service", "messageboard:80 ClusterIP",
    fc="#FFF7E8", ec=ORANGE, fs=10, sub_fs=7.8)

box(ax, 1.0, 2.7, 2.0, 0.95, "web Pod 1", "messageboard:1.0\nFlask · 探针", fc=PALE, ec=BLUE, fs=10)
box(ax, 3.6, 2.7, 2.0, 0.95, "web Pod 2", "messageboard:1.0\nFlask · 探针", fc=PALE, ec=BLUE, fs=10)
arrow(ax, 4.85, 4.05, 2.2, 3.68)
arrow(ax, 5.35, 4.05, 4.4, 3.68, "负载均衡", lx=5.75, ly=3.85)
ax.text(4.55, 2.42, "Deployment ×2 副本（PDB minAvailable=1）",
        ha="center", fontsize=8.5, color="#555")

box(ax, 7.2, 2.75, 2.3, 0.7, "mysql-0（StatefulSet）", None, fc="#EAF4EA", ec=GREEN, fs=10)
box(ax, 7.2, 1.8, 2.3, 0.6, "PVC data-mysql-0（2Gi）", None, fc="#F5F5F5", ec=GRAY, fs=8.8)
arrow(ax, 8.35, 2.73, 8.35, 2.42)
arrow(ax, 5.62, 3.1, 7.18, 3.1, "PyMySQL :3306", lx=6.4, ly=3.32)

box(ax, 0.7, 1.45, 2.5, 0.68, "ConfigMap app-config", "DB_HOST / DB_NAME / 欢迎语",
    fc="#F3EEFB", ec="#7E6BB5", fs=9, sub_fs=7.8)
box(ax, 0.7, 0.5, 2.5, 0.68, "Secret db-secret", "DB_USER / DB_PASSWORD",
    fc="#F3EEFB", ec="#7E6BB5", fs=9, sub_fs=7.8)
arrow(ax, 1.95, 2.15, 1.95, 2.68, "envFrom 注入", lx=1.28, ly=2.42,
      color="#7E6BB5", ls="--")

fig.savefig(OUT / "fig1_architecture.png", dpi=200, bbox_inches="tight", facecolor="white")
plt.close(fig)

# ---------- 图 2：消融分层图 ----------
fig, ax = plt.subplots(figsize=(9.4, 6.0))
ax.set_xlim(0, 10); ax.set_ylim(0.6, 6.6); ax.axis("off")

layers = [
    ("L3 编排层  Kubernetes（minikube v1.39 · K8s v1.33.0）",
     "Deployment · Service · Ingress · StatefulSet · PDB · ConfigMap/Secret", 4.85, "#D6E6F7"),
    ("L2 容器层  Docker Engine（OrbStack）",
     "Dockerfile · docker-compose · 镜像 messageboard:1.0", 3.75, "#E3F0DC"),
    ("L1 虚拟化层  Lima 2.2（Virtualization.framework vz）",
     "Ubuntu 24.04 ARM64 · 独立内核 6.8 · 2C/4GiB", 2.65, "#FDF3E3"),
    ("L0 硬件/宿主机  MacBook Air（Apple M5 · 16GB · macOS 26.6.2）",
     "同一份 Flask 应用 + SQLite 直跑", 1.55, "#F2F2F2"),
]
for title, sub, y, color in layers:
    ax.add_patch(FancyBboxPatch((0.6, y), 6.2, 1.0,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc=color, ec=NAVY, lw=1.1))
    ax.text(3.7, y + 0.65, title, ha="center", fontsize=10.5, fontweight="bold")
    ax.text(3.7, y + 0.28, sub, ha="center", fontsize=8.5, color="#555")

metrics = [
    ("应用启动 0.15s\n进程 RSS 27MB", 5.35),
    ("冷启动 11s\nVM 内应用 2.78s", 4.25),
    ("启动 0.21s\n镜像 222MB / 48.6MB", 3.15),
    ("apply→就绪 18s\nPod 重建 ~8s", 2.05),
]
ax.text(8.55, 6.28, "关键计时（消融观测点）", ha="center", fontsize=10,
        color=NAVY, fontweight="bold")
for text, yc in metrics:
    ax.add_patch(FancyBboxPatch((7.5, yc - 0.45), 2.2, 0.9,
                                boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc="white", ec=BLUE, lw=1.0))
    ax.text(8.6, yc, text, ha="center", va="center", fontsize=8.8, color="#333")
    arrow(ax, 6.85, yc, 7.45, yc, color=BLUE, lw=1.1)

for y in (4.75, 3.65, 2.55):
    arrow(ax, 3.7, y + 0.08, 3.7, y - 0.08, color=NAVY, lw=1.1)

fig.savefig(OUT / "fig2_ablation_layers.png", dpi=200, bbox_inches="tight", facecolor="white")
plt.close(fig)
print("figures regenerated")
