#!/bin/bash
# 截图素材：各层环境资源占用汇总
set -x
docker stats --no-stream minikube
limactl ls
ps aux | grep "Virtualization.fra" | grep -v grep \
  | awk '{printf "Virtualization.framework(vz VM) RSS=%.0fMB\n", $6/1024}'
