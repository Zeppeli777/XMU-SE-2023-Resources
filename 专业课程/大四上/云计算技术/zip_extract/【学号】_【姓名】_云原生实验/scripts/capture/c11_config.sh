#!/bin/bash
# 截图素材：PDB / ConfigMap / Secret 注入 / StatefulSet 持久化
set -x
kubectl -n messageboard describe pdb messageboard
kubectl -n messageboard exec deploy/messageboard -- sh -c \
  'echo DB_HOST=$DB_HOST DB_NAME=$DB_NAME DB_PASSWORD=$DB_PASSWORD | sed "s/DB_PASSWORD=.*/DB_PASSWORD=***/"'
IP=$(minikube ip)
NP=$(kubectl -n messageboard get svc messageboard -o jsonpath='{.spec.ports[0].nodePort}')
curl -s -X POST http://$IP:$NP/api/messages -H 'Content-Type: application/json' \
  -d '{"author":"【姓名】","content":"K8s 集群里的留言（L3）"}'
echo
kubectl -n messageboard exec mysql-0 -- mysql --default-character-set=utf8mb4 -uroot -pmbs3cret messageboard \
  -e "SELECT id, author, content FROM messages;" 2>/dev/null
kubectl -n messageboard delete pod -l tier=web --wait=false >/dev/null
kubectl -n messageboard wait --for=condition=ready pod -l tier=web --timeout=180s >/dev/null
curl -s http://$IP:$NP/api/messages | python3 -m json.tool
