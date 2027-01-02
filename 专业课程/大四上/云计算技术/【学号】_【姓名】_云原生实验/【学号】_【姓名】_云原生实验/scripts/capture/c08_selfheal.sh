#!/bin/bash
# 截图素材：删除 Pod 自愈 + 持续访问不中断（后台探活循环不回显）
set -x
IP=$(minikube ip)
NP=$(kubectl -n messageboard get svc messageboard -o jsonpath='{.spec.ports[0].nodePort}')
POD=$(kubectl -n messageboard get pods -l tier=web -o jsonpath='{.items[0].metadata.name}')
set +x
(while true; do
  curl -s -o /dev/null -w '%{http_code}\n' --max-time 2 http://$IP:$NP/api/healthz 2>/dev/null
  sleep 0.3
done > /tmp/health_codes.txt) &
LOOP=$!
sleep 2
set -x
kubectl -n messageboard delete pod $POD --wait=false
kubectl -n messageboard get pods -l tier=web --no-headers
sleep 8
kubectl -n messageboard get pods -l tier=web --no-headers
sleep 25
kubectl -n messageboard get pods -l tier=web --no-headers
set +x
kill $LOOP 2>/dev/null
TOTAL=$(wc -l < /tmp/health_codes.txt | tr -d ' ')
FAIL=$(grep -cv '200' /tmp/health_codes.txt || true)
echo "持续访问 $TOTAL 次，非 200 响应: $FAIL 次"
