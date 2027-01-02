#!/bin/bash
# 截图素材：kubectl apply 全套资源与 PVC/PDB/Ingress 状态（先删 namespace 全新部署）
set -x
kubectl delete namespace messageboard --wait=true --timeout=90s 2>/dev/null | tail -1
kubectl apply -f k8s/
kubectl -n messageboard wait --for=condition=ready pod -l tier=db --timeout=300s
kubectl -n messageboard wait --for=condition=ready pod -l tier=web --timeout=300s
kubectl -n messageboard get pods
kubectl -n messageboard get svc,pvc,pdb
kubectl -n messageboard get ingress
