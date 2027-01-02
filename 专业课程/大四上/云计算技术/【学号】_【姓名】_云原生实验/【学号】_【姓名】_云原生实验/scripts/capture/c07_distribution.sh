#!/bin/bash
# 截图素材：NodePort 暴露后的多副本请求分发
set -x
kubectl -n messageboard patch svc messageboard -p '{"spec":{"type":"NodePort"}}' >/dev/null
NP=$(kubectl -n messageboard get svc messageboard -o jsonpath='{.spec.ports[0].nodePort}')
IP=$(minikube ip)
set +x
echo "访问入口: http://$IP:$NP"
for i in $(seq 1 10); do
  echo "第${i}次请求 → $(curl -s http://$IP:$NP/api/whoami \
    | python3 -c 'import json,sys;print(json.load(sys.stdin)["instance"])')"
  sleep 0.2
done
