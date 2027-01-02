#!/bin/bash
# 截图素材：minikube 搭建集群（现成 profile 快速启动）
set -x
minikube start --driver=docker --binary-mirror=https://dl.k8s.io \
  --image-repository=registry.cn-hangzhou.aliyuncs.com/google_containers \
  --kubernetes-version=v1.33.0 --cpus=4 --memory=6gb
kubectl get nodes
