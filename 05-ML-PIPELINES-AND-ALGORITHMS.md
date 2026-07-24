# Machine Learning Pipelines & Predictive Algorithms

## Overview

The ML core of CIN provides predictive, prescriptive, and diagnostic capabilities across 100M+ FIRs. It is designed around **Heterogeneous Temporal Graph Neural Networks (HTGNNs)**, **High-Dimensional Behavioral Embeddings**, and **Probabilistic Risk Calibration**.

---

## ML Pipeline Directory Structure

```
ml_pipelines/
├── config/
│   ├── gnn_config.yaml
│   └── embeddings.yaml
├── data/
│   ├── feature_store/           # Feast feature store definitions
│   └── data_loaders/            # PyTorch Geometric dataset loaders
├── models/
│   ├── gnn/                     # Heterogeneous Graph SAGE & TGN
│   │   ├── graph_sage.py
│   │   ├── tgn_layer.py
│   │   └── node2vec.py
│   ├── profiling/               # Behavioral Fingerprinting
│   │   ├── mo_clustering.py
│   │   └── offender_profiler.py
│   ├── forecasting/             # Spatial Drift & Hotspot Prediction
│   │   ├── spatial_drift.py
│   │   └── temporal_hawkes.py
│   └── financial/               # Hawala & Shell Company Network Detection
│       └── transaction_gnn.py
├── pipelines/
│   ├── train_gnn.py
│   ├── infer_suspect_risk.py
│   └── cluster_mo_embeddings.py
└── tests/
    ├── test_graph_sage.py
    └── test_tgn.py
```

---

## Machine Learning Algorithms Comparison

| Task | Selected Algorithm | Alternative Considered | Why Selected over Alternative |
|------|--------------------|------------------------|-------------------------------|
| **Link Prediction / Gang Evolution** | **Temporal Graph Networks (TGN)** | Static GraphSAGE | TGN updates node states continuously over time using memory modules; static GraphSAGE ignores time evolution of gangs. |
| **Suspect Embedding** | **Heterogeneous Node2Vec + PyG** | Classic DeepWalk | Node2Vec supports biased random walks ($p, q$ parameters) across multi-entity nodes (Person, FIR, Location, Vehicle). |
| **MO Clustering** | **HDBSCAN on Sentence-Transformers** | K-Means | HDBSCAN detects arbitrary density-based cluster shapes and flags unclustered noise (unique MOs) without setting fixed $K$. |
| **Hotspot Prediction** | **Spatio-Temporal Hawkes Processes** | Standard Kernel Density Estimation (KDE) | Hawkes processes capture self-exciting point processes (crime near-repeats) rather than static historical density. |
| **Financial Crime & Hawala** | **Sub-graph Isomorphism + GNN** | Rule-based SQL queries | GNN identifies complex cyclic money transfers and multi-layered shell transfers that static SQL rules miss. |
| **Probabilistic Suspect Ranking** | **Dynamic Bayesian Nets + XGBoost** | Logistic Regression | Bayesian nets model missing evidence dependencies and output full probability distributions with calibrated uncertainty. |

---

## Algorithm Specifications & Mathematical Formulations

### 1. Temporal Graph Networks (TGN) for Gang Evolution

For a temporal graph with events $(u, v, t, e_{uv})$, node $u$ updates its memory state $s_u(t)$ via:

$$m_u(t) = \text{Message}(s_u(t^-), s_v(t^-), \Delta t, e_{uv})$$

$$s_u(t) = \text{GRU}(m_u(t), s_u(t^-))$$

The node embedding $z_u(t)$ incorporates $k$-hop temporal neighborhood aggregations:

$$z_u(t) = \sum_{v \in \mathcal{N}(u)} W \cdot s_v(t)$$

### 2. Spatio-Temporal Hawkes Process for Crime Hotspot Prediction

The intensity function $\lambda(t, x, y)$ for crime occurrence at position $(x, y)$ and time $t$:

$$\lambda(t, x, y) = \mu(x, y) + \sum_{t_i < t} g(t - t_i, x - x_i, y - y_i)$$

where $g(\Delta t, \Delta x, \Delta y) = \alpha \exp(-\gamma \Delta t) \cdot \frac{1}{2\pi\sigma^2} \exp\left(-\frac{\Delta x^2 + \Delta y^2}{2\sigma^2}\right)$ captures repeat victimization and geographic drift.

---

## PyTorch PyG Implementation Sample (`models/gnn/tgn_layer.py`)

```python
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import SAGEConv

class TemporalGangGNN(nn.Module):
    def __init__(self, in_channels: int, hidden_channels: int, out_channels: int):
        super(TemporalGangGNN, self).__init__()
        self.conv1 = SAGEConv(in_channels, hidden_channels, aggr='mean')
        self.conv2 = SAGEConv(hidden_channels, hidden_channels, aggr='max')
        self.gru = nn.GRUCell(hidden_channels, hidden_channels)
        self.classifier = nn.Linear(hidden_channels, out_channels)

    def forward(self, x, edge_index, prev_memory=None):
        # 1. First GNN Layer
        h = self.conv1(x, edge_index)
        h = F.relu(h)
        h = F.dropout(h, p=0.2, training=self.training)
        
        # 2. Second GNN Layer
        h = self.conv2(h, edge_index)
        h = F.relu(h)

        # 3. Temporal Memory GRU Step
        if prev_memory is not None:
            memory = self.gru(h, prev_memory)
        else:
            memory = h

        # 4. Link / Risk Prediction Head
        logits = self.classifier(memory)
        return torch.sigmoid(logits), memory

if __name__ == "__main__":
    model = TemporalGangGNN(in_channels=128, hidden_channels=256, out_channels=1)
    x = torch.randn((100, 128))
    edge_index = torch.randint(0, 100, (2, 500))
    probs, memory = model(x, edge_index)
    print(f"Predicted Suspect Risk Probabilities shape: {probs.shape}")
```
