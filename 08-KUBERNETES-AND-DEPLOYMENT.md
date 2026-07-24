# Kubernetes Deployment, CI/CD & MLOps Infrastructure

## Overview

The CIN infrastructure is fully containerized and orchestrated using **Kubernetes (K8s)** with dedicated GPU node pools for model inference, auto-scaling Horizontal Pod Autoscalers (HPA), and automated MLOps model tracking via **Feast** and **MLflow**.

---

## Deployment Architecture Diagram

```
                             ┌───────────────────────────────┐
                             │    KUBERNETES CLUSTER (K8S)   │
                             └───────────────┬───────────────┘
                                             │
      ┌──────────────────────────────────────┼──────────────────────────────────────┐
      │                                      │                                      │
┌─────▼───────────────────┐        ┌─────────▼──────────────┐            ┌──────────▼───────────┐
│ CPU NODE POOL           │        │ GPU NODE POOL          │            │ DATA NODE POOL       │
│ - api-gateway (Replicas)│        │ - vLLM Inference       │            │ - Neo4j StatefulSet  │
│ - graph-service         │        │ - PyTorch PyG GNN      │            │ - Qdrant Vector DB   │
│ - case-service          │        │ - Whisper Speech ASR   │            │ - Postgres / Redis   │
└─────────────────────────┘        └────────────────────────┘            └──────────────────────┘
```

---

## 1. Kubernetes Manifest: API Gateway Service (`deploy/k8s/api-gateway.yaml`)

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: cin-api-gateway
  namespace: cin-prod
  labels:
    app.kubernetes.io/name: cin-api-gateway
    app.kubernetes.io/component: gateway
spec:
  replicas: 5
  selector:
    matchLabels:
      app: cin-api-gateway
  template:
    metadata:
      labels:
        app: cin-api-gateway
    spec:
      containers:
      - name: api-gateway
        image: registry.police.karnataka.gov.in/cin/api-gateway:v1.4.2
        imagePullPolicy: IfNotPresent
        ports:
        - containerPort: 8080
          name: http
        - containerPort: 9090
          name: metrics
        resources:
          requests:
            cpu: "1000m"
            memory: "2Gi"
          limits:
            cpu: "4000m"
            memory: "8Gi"
        env:
        - name: REDIS_URL
          value: "redis://redis-cluster.cin-prod.svc.cluster.local:6379"
        - name: RUST_LOG
          value: "info,cin_api_gateway=debug"
        livenessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 5
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8080
          initialDelaySeconds: 2
          periodSeconds: 5

---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: cin-api-gateway-hpa
  namespace: cin-prod
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: cin-api-gateway
  minReplicas: 3
  maxReplicas: 25
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
```

---

## 2. GitHub Actions CI/CD Pipeline (`.github/workflows/deploy.yml`)

```yaml
name: CIN CI/CD Production Deployment Pipeline

on:
  push:
    branches: [ main ]

jobs:
  test-rust:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Install Rust Toolchain
        uses: dtolnay/rust-toolchain@stable
      - name: Run Cargo Test Workspace
        run: cargo test --workspace --all-targets

  build-and-push:
    needs: test-rust
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v2
      - name: Build Rust API Gateway Image
        run: |
          docker build -t registry.police.karnataka.gov.in/cin/api-gateway:${{ github.sha }} -f services/api-gateway/Dockerfile .
      - name: Deploy to Kubernetes
        run: |
          kubectl apply -f deploy/k8s/
```
