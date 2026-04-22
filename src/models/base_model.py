"""Abstract base class for all predictive maintenance models."""
from abc import ABC, abstractmethod
import torch


class BaseModel(ABC):
    def __init__(self, model_name: str):
        self.model_name = model_name
        self.model = None

    @abstractmethod
    def build(self, **kwargs):
        pass

    @abstractmethod
    def train(self, X_train, y_train=None, **kwargs):
        pass

    @abstractmethod
    def predict(self, X):
        pass

    def save(self, path: str):
        torch.save(self.model.state_dict(), path)

    def load(self, path: str):
        self.model.load_state_dict(torch.load(path, map_location="cpu"))
        self.model.eval()
