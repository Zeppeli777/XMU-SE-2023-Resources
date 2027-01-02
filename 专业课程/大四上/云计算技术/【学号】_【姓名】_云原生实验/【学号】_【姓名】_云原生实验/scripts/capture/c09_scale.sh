#!/bin/bash
# 截图素材：扩缩容 2→4→2 与资源占用变化（分发循环不回显）
set -x
kubectl top pod -n messageboard
kubectl -n messageboard scale deploy messageboard --replicas=4
kubectl -n messageboard wait --for=condition=ready pod -l tier=web --timeout=180s >/dev/null
kubectl -n messageboard get pods -l tier=web --no-headers
IP=$(minikube ip)
NP=$(kubectl -n messageboard get svc messageboard -o jsonpath='{.spec.ports[0].nodePort}')
set +x
for i in $(seq 1 8); do
  curl -s http://$IP:$NP/api/whoami | python3 -c 'import json,sys;print(json.load(sys.stdin)["instance"])'
  sleep 0.2
done | sort | uniq -c
set -x
kubectl top pod -n messageboard
kubectl -n messageboard scale deploy messageboard --replicas=2
sleep 10
kubectl -n messageboard get pods -l tier=web --no-headers
