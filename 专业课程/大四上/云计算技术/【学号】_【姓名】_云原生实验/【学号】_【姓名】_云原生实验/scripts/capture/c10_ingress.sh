#!/bin/bash
# 截图素材：Ingress 按域名路由验证
set -x
kubectl -n ingress-nginx port-forward svc/ingress-nginx-controller 8280:80 >/dev/null 2>&1 &
PF=$!
sleep 3
curl -s -H 'Host: messageboard.local' http://127.0.0.1:8280/api/whoami | python3 -m json.tool
curl -s -H 'Host: messageboard.local' http://127.0.0.1:8280/ | grep -o '<title>.*</title>'
kill $PF
