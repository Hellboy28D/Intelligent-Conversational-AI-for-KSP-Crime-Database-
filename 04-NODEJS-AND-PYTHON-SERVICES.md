# Node.js & Python Backend Microservices Architecture

## Overview

Per project requirements, the Crime Intelligence Nexus (CIN) platform is built using a decoupled architecture:
1. **Node.js (Express / Fastify)**: High-throughput API Gateway, Case Service, Graph Service (Neo4j driver), Auth/ABAC Middleware, and Cryptographic Hash-Chained Audit Ledger.
2. **Python (FastAPI / PyTorch / PyG)**: Multi-Agent AI Engine, GraphRAG reasoning, Temporal Graph Neural Networks (TGN), and Modus Operandi density clustering.

```
       ┌────────────────────────────────────────────────────────┐
       │             CLIENT / OFFICER REQUEST                   │
       └───────────────────────────┬────────────────────────────┘
                                   │ (REST / WebSockets)
       ┌───────────────────────────▼────────────────────────────┐
       │             NODE.JS EXPRESS API GATEWAY                │
       │  - ABAC Security Policy Engine                         │
       │  - SHA-256 Hash-Chained Audit Ledger                   │
       └───────────────┬────────────────────────┬───────────────┘
                       │                        │
       ┌───────────────▼────────┐      ┌────────▼───────────────┐
       │ NODE.JS SERVICES       │      │ PYTHON AI & ML        │
       │ - Graph Service (Neo4j)│      │ - FastAPI Agent Engine│
       │ - Case Service (Postgres)│      │ - PyTorch GNN Models  │
       └────────────────────────┘      └────────────────────────┘
```

---

## Service Specifications

| Service | Language / Stack | Primary Responsibilities | Entry Point |
|---------|------------------|--------------------------|-------------|
| `api-gateway` | Node.js (Express) | Routing, ABAC evaluation, cryptographic audit logging | `services/api-gateway/index.js` |
| `graph-service` | Node.js (Neo4j Driver) | Subgraph extraction, Cypher query execution | `services/graph-service/index.js` |
| `case-service` | Node.js (pg Pool) | FIR lifecycle management, Postgres PostGIS queries | `services/case-service/index.js` |
| `ai-service` | Python (FastAPI / PyTorch) | Multi-Agent investigation, GraphRAG reasoning | `ai_service/main.py` |
| `ml_pipelines` | Python (PyG / Scikit-learn)| GNN link prediction, MO clustering, spatial drift | `ml_pipelines/models/gnn/tgn_layer.py` |
