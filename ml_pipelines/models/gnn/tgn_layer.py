import torch
import torch.nn as nn
import torch.nn.functional as F
from torch_geometric.nn import SAGEConv


class TemporalGangGNN(nn.Module):
    """
    Temporal Graph Neural Network for:
    - Gang detection
    - Link prediction
    - Repeat offender prediction
    - Risk scoring
    """

    def __init__(
        self,
        in_channels: int = 128,
        hidden_channels: int = 256,
        out_channels: int = 1,
    ):
        super().__init__()

        self.conv1 = SAGEConv(in_channels, hidden_channels, aggr="mean")
        self.conv2 = SAGEConv(hidden_channels, hidden_channels, aggr="max")

        self.gru = nn.GRUCell(hidden_channels, hidden_channels)

        self.classifier = nn.Linear(hidden_channels, out_channels)

    def forward(self, x, edge_index, prev_memory=None):

        h = self.conv1(x, edge_index)
        h = F.relu(h)
        h = F.dropout(h, p=0.2, training=self.training)

        h = self.conv2(h, edge_index)
        h = F.relu(h)

        if prev_memory is None:
            prev_memory = torch.zeros_like(h)

        memory = self.gru(h, prev_memory)

        logits = self.classifier(memory)

        probabilities = torch.sigmoid(logits)

        return probabilities, memory


def create_dummy_graph():

    num_nodes = 100
    num_edges = 500
    feature_dim = 128

    x = torch.randn(num_nodes, feature_dim)

    edge_index = torch.randint(
        0,
        num_nodes,
        (2, num_edges),
        dtype=torch.long,
    )

    return x, edge_index


def main():

    print("=" * 60)
    print(" Karnataka Police Temporal Gang GNN ")
    print("=" * 60)

    model = TemporalGangGNN()

    x, edge_index = create_dummy_graph()

    probs, memory = model(x, edge_index)

    print("Inference successful!")
    print("Probability shape :", probs.shape)
    print("Memory shape      :", memory.shape)
    print("Average risk      :", probs.mean().item())


if __name__ == "__main__":
    main()