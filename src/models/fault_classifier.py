"""CNN-based fault classifier on FFT spectrograms."""
import numpy as np
import torch
import torch.nn as nn
from .base_model import BaseModel

FAULT_CLASSES = ["normal", "bearing", "gearbox", "rotor", "stator", "imbalance"]


class SpectrogramCNN(nn.Module):
    def __init__(self, num_classes: int = 6):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 32, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(32, 64, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(64, 128, 3, padding=1), nn.ReLU(), nn.AdaptiveAvgPool2d((4, 4)),
        )
        self.classifier = nn.Sequential(
            nn.Flatten(), nn.Linear(128 * 16, 256), nn.ReLU(),
            nn.Dropout(0.4), nn.Linear(256, num_classes),
        )

    def forward(self, x):
        return self.classifier(self.features(x))


class FaultClassifier(BaseModel):
    def __init__(self, num_classes: int = 6):
        super().__init__("fault_classifier")
        self.num_classes = num_classes
        self.classes = FAULT_CLASSES

    def build(self, **kwargs):
        self.model = SpectrogramCNN(self.num_classes)
        return self

    def train(self, X_train, y_train, epochs: int = 100, lr: float = 0.0005):
        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        criterion = nn.CrossEntropyLoss()
        X = torch.FloatTensor(X_train)
        y = torch.LongTensor(y_train)
        self.model.train()
        for epoch in range(epochs):
            optimizer.zero_grad()
            logits = self.model(X)
            loss = criterion(logits, y)
            loss.backward()
            optimizer.step()
            if epoch % 20 == 0:
                acc = (logits.argmax(1) == y).float().mean()
                print(f"Epoch {epoch}: loss={loss.item():.4f} acc={acc:.3f}")

    def predict(self, X):
        self.model.eval()
        with torch.no_grad():
            probs = torch.softmax(self.model(torch.FloatTensor(X)), dim=1).numpy()
        return probs.argmax(axis=1), probs
