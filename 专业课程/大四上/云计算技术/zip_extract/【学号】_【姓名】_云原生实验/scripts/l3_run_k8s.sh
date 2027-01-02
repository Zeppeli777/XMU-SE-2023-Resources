#!/bin/bash
# L3 K8s 编排层实验：部署 → 多副本分发 → 自愈 → 扩缩容 → Ingress → PDB
cd "$(dirname "$0")/.."
K=kubectl
: > logs/l3_k8s_run.txt
exec > >(tee -a logs/l3_k8s_run.txt) 2>&1

echo "== L3-a 部署全套资源（namespace/ConfigMap/Secret/StatefulSet/Deployment/Service/Ingress/PDB） =="
START=$(python3 -c 'import time;print(time.time())')
$K apply -f k8s/
echo "--- 等待 mysql（StatefulSet）就绪"
$K -n messageboard wait --for=condition=ready pod -l tier=db --timeout=300s
echo "--- 等待应用 Deployment 就绪"
$K -n messageboard wait --for=condition=ready pod -l tier=web --timeout=300s
END=$(python3 -c 'import time;print(time.time())')
python3 -c "print(f'apply 到全部就绪: {$END-$START:.0f}s（含 MySQL 初始化与两次调度）')"
$K -n messageboard get pods -o wide
$K -n messageboard get svc,pvc,pdb
$K -n messageboard get ingress

echo
echo "== L3-b 暴露 NodePort，验证多副本请求分发 =="
$K -n messageboard patch svc messageboard -p '{"spec":{"type":"NodePort"}}' >/dev/null
NP=$($K -n messageboard get svc messageboard -o jsonpath='{.spec.ports[0].nodePort}')
IP=$(minikube ip)
echo "访问入口: http://$IP:$NP"
for i in $(seq 1 8); do
  curl -s http://$IP:$NP/api/whoami | python3 -c 'import json,sys;d=json.load(sys.stdin);print(f"第'"$i"'次请求 → 实例 {d[\"instance\"]}（{d[\"platform\"]}）")'
  sleep 0.3
done

echo
echo "== L3-c 自愈：手动删除一个 Pod，持续访问验证服务不中断 =="
POD=$($K -n messageboard get pods -l tier=web -o jsonpath='{.items[0].metadata.name}')
: > logs/health_codes.txt
(while true; do echo "$(date +%H:%M:%S) $(curl -s -o /dev/null -w '%{http_code}' --max-time 2 http://$IP:$NP/api/healthz 2>/dev/null)" >> logs/health_codes.txt; sleep 0.3; done) &
LOOP=$!
sleep 2
echo "删除 Pod: $POD"
$K -n messageboard delete pod $POD --wait=false
echo "--- T+0s"
$K -n messageboard get pods -l tier=web --no-headers
sleep 8
echo "--- T+8s（重建中）"
$K -n messageboard get pods -l tier=web --no-headers
sleep 25
echo "--- T+33s（新 Pod 已就绪）"
$K -n messageboard get pods -l tier=web --no-headers
kill $LOOP 2>/dev/null
TOTAL=$(wc -l < logs/health_codes.txt)
FAIL=$(grep -cv ' 200$' logs/health_codes.txt || true)
echo "持续访问 $TOTAL 次，其中非 200 响应: $FAIL 次"
grep -v ' 200$' logs/health_codes.txt | head -5

echo
echo "== L3-d 扩缩容：2 副本 → 4 副本 → 2 副本 =="
echo "--- 扩容前 top（需 metrics-server，稍等采集）"
for i in $(seq 1 10); do $K top pod -n messageboard 2>/dev/null && break; sleep 5; done
$K -n messageboard scale deploy messageboard --replicas=4
$K -n messageboard wait --for=condition=ready pod -l tier=web --timeout=180s
$K -n messageboard get pods -l tier=web --no-headers
echo "--- 扩容到 4 副本后的请求分发"
for i in $(seq 1 8); do
  curl -s http://$IP:$NP/api/whoami | python3 -c 'import json,sys;print(json.load(sys.stdin)["instance"])'
  sleep 0.2
done | sort | uniq -c
echo "--- 扩容后 top"
$K top pod -n messageboard
$K -n messageboard scale deploy messageboard --replicas=2
sleep 12
$K -n messageboard get pods -l tier=web --no-headers

echo
echo "== L3-e Ingress 验证（nginx 控制器 + messageboard.local 域名） =="
$K -n ingress-nginx port-forward svc/ingress-nginx-controller 8280:80 >/dev/null 2>&1 &
PF=$!; sleep 4
curl -s -H 'Host: messageboard.local' http://127.0.0.1:8280/api/whoami | python3 -m json.tool
echo "--- 首页 HTML 标题"
curl -s -H 'Host: messageboard.local' http://127.0.0.1:8280/ | grep -o '<title>.*</title>'
kill $PF 2>/dev/null

echo
echo "== L3-f PDB / ConfigMap / Secret 生效验证 =="
$K -n messageboard describe pdb messageboard | sed -n '/Spec/,/Selector/p'
echo "--- 应用容器内的环境变量（来自 ConfigMap 与 Secret）"
$K -n messageboard exec deploy/messageboard -- sh -c 'echo DB_HOST=$DB_HOST DB_NAME=$DB_NAME DB_PASSWORD=$DB_PASSWORD | sed "s/DB_PASSWORD=.*/DB_PASSWORD=***/"'
echo "--- 留言写入 MySQL（StatefulSet 持久化）"
curl -s -X POST http://$IP:$NP/api/messages -H 'Content-Type: application/json' \
  -d '{"author":"【姓名】","content":"K8s 集群里的留言（L3）"}'
echo
$K -n messageboard exec mysql-0 -- mysql --default-character-set=utf8mb4 -uroot -pmbs3cret messageboard \
  -e "SELECT id, author, content FROM messages;" 2>/dev/null
echo "--- 删除应用 Pod 后留言仍在（StatefulSet + PVC 持久化）"
$K -n messageboard delete pod -l tier=web --wait=false >/dev/null
$K -n messageboard wait --for=condition=ready pod -l tier=web --timeout=180s >/dev/null
curl -s http://$IP:$NP/api/messages | python3 -m json.tool
