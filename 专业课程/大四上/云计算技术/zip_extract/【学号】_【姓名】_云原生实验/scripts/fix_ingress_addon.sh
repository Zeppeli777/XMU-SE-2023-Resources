#!/bin/bash
# ingress 插件在国内镜像源下的修复流程（v2）：
#  1) minikube 默认把插件镜像改写到 aliyun 并按 digest 拉取，但 aliyun digest 对不上
#     → 启用后把 Deployment/Job 的镜像引用改为 tag-only（镜像已 minikube image load 灌入）
#  2) docker 驱动下 hostPort 80/443 分配失败（"didn't have free ports"）
#     → 去掉 hostPort，后面用 kubectl port-forward 验证 Ingress
set -x
CERT="registry.cn-hangzhou.aliyuncs.com/google_containers/kube-webhook-certgen:v1.6.9"
CTRL="registry.cn-hangzhou.aliyuncs.com/google_containers/nginx-ingress-controller:v1.15.1"

minikube addons disable ingress >/dev/null 2>&1
minikube addons enable ingress >/dev/null 2>&1 &
ENABLE_PID=$!
sleep 12

# Deployment：tag-only 镜像 + 去掉 hostPort
kubectl -n ingress-nginx patch deploy ingress-nginx-controller --type=json \
  -p="[{\"op\":\"replace\",\"path\":\"/spec/template/spec/containers/0/image\",\"value\":\"$CTRL\"},
       {\"op\":\"replace\",\"path\":\"/spec/template/spec/containers/0/ports\",
        \"value\":[{\"containerPort\":80,\"name\":\"http\",\"protocol\":\"TCP\"},
                   {\"containerPort\":443,\"name\":\"https\",\"protocol\":\"TCP\"},
                   {\"containerPort\":8443,\"name\":\"webhook\",\"protocol\":\"TCP\"}]}]" >/dev/null

# Job：取出 spec → 去 digest、去自动生成的 uid 标签与 selector → 重建
for JOB in ingress-nginx-admission-create ingress-nginx-admission-patch; do
  for i in 1 2 3 4 5; do
    kubectl -n ingress-nginx get job $JOB -o json > /tmp/$JOB.json 2>/dev/null && break
    sleep 2
  done
  python3 - "$JOB" "$CERT" <<'EOF'
import json, sys
job, cert = sys.argv[1], sys.argv[2]
j = json.load(open(f"/tmp/{job}.json"))
j["spec"]["template"]["spec"]["containers"][0]["image"] = cert
tpl_labels = j["spec"]["template"]["metadata"]["labels"]
for k in ("controller-uid", "batch.kubernetes.io/controller-uid"):
    tpl_labels.pop(k, None)
j["spec"].pop("selector", None)
json.dump(j, open(f"/tmp/{job}.fixed.json", "w"))
EOF
  kubectl -n ingress-nginx delete job $JOB --force --grace-period=0 >/dev/null 2>&1
  kubectl -n ingress-nginx create -f /tmp/$JOB.fixed.json >/dev/null && echo "$JOB 已用 tag-only 镜像重建"
done

kill $ENABLE_PID 2>/dev/null
echo "--- 等待 admission job 完成 ---"
kubectl -n ingress-nginx wait --for=condition=complete job/ingress-nginx-admission-create --timeout=120s
kubectl -n ingress-nginx wait --for=condition=complete job/ingress-nginx-admission-patch --timeout=120s
echo "--- 等待 controller 就绪 ---"
kubectl -n ingress-nginx wait --for=condition=ready pod -l app.kubernetes.io/component=controller --timeout=180s
kubectl -n ingress-nginx get pods
