"""LSTM Autoencoder for unsupervised anomaly detection."""
import numpy as np
import torch
import torch.nn as nn
from .base_model import BaseModel


class LSTMAutoencoder(nn.Module):
    def __init__(self, input_size: int, hidden_size: int = 128, num_layers: int = 2):
        super().__init__()
        self.encoder = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True)
        self.decoder = nn.LSTM(hidden_size, input_size, num_layers, batch_first=True)

    def forward(self, x):
        _, (h, c) = self.encoder(x)
        dec_input = h[-1].unsqueeze(1).repeat(1, x.size(1), 1)
        out, _ = self.decoder(dec_input)
        return out


class AnomalyDetector(BaseModel):
    def __init__(self, input_size: int = 7, hidden_size: int = 128, threshold: float = 0.85):
        super().__init__("anomaly_detector")
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.threshold = threshold

    def build(self, **kwargs):
        self.model = LSTMAutoencoder(self.input_size, self.hidden_size)
        return self

    def train(self, X_train, y_train=None, epochs: int = 50, lr: float = 0.001):
        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        criterion = nn.MSELoss()
        X = torch.FloatTensor(X_train)
        self.model.train()
        for epoch in range(epochs):
            optimizer.zero_grad()
            loss = criterion(self.model(X), X)
            loss.backward()
            optimizer.step()
            if epoch % 10 == 0:
                print(f"Epoch {epoch}: loss={loss.item():.6f}")

    def predict(self, X) -> np.ndarray:
        self.model.eval()
        with torch.no_grad():
            recon = self.model(torch.FloatTensor(X)).numpy()
        return np.mean((X - recon) ** 2, axis=(1, 2))

    def is_anomaly(self, score: float) -> bool:
        return score > self.threshold
