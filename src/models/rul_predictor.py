"""Transformer-based Remaining Useful Life (RUL) regression."""
import numpy as np
import torch
import torch.nn as nn
from .base_model import BaseModel


class RULTransformer(nn.Module):
    def __init__(self, input_size: int, d_model: int = 128, nhead: int = 8, num_layers: int = 4):
        super().__init__()
        self.embed = nn.Linear(input_size, d_model)
        enc_layer = nn.TransformerEncoderLayer(d_model, nhead, batch_first=True)
        self.transformer = nn.TransformerEncoder(enc_layer, num_layers=num_layers)
        self.head = nn.Linear(d_model, 1)

    def forward(self, x):
        x = self.embed(x)
        x = self.transformer(x)
        return self.head(x[:, -1, :]).squeeze(-1)


class RULPredictor(BaseModel):
    def __init__(self, input_size: int = 7, d_model: int = 128):
        super().__init__("rul_predictor")
        self.input_size = input_size
        self.d_model = d_model

    def build(self, **kwargs):
        self.model = RULTransformer(self.input_size, self.d_model)
        return self

    def train(self, X_train, y_train, epochs: int = 80, lr: float = 0.001):
        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        criterion = nn.MSELoss()
        X = torch.FloatTensor(X_train)
        y = torch.FloatTensor(y_train)
        self.model.train()
        for epoch in range(epochs):
            optimizer.zero_grad()
            loss = criterion(self.model(X), y)
            loss.backward()
            optimizer.step()
            if epoch % 20 == 0:
                print(f"Epoch {epoch}: RMSE={loss.item()**0.5:.2f} days")

    def predict(self, X) -> np.ndarray:
        self.model.eval()
        with torch.no_grad():
            preds = self.model(torch.FloatTensor(X)).numpy()
        return np.clip(preds, 0, None)
