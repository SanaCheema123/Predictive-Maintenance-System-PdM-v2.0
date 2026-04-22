"""Data drift detection using KS test."""
import numpy as np
from scipy import stats


class DriftDetector:
    def __init__(self, p_threshold: float = 0.05):
        self.p_threshold = p_threshold
        self._reference = {}

    def set_reference(self, feature_name: str, data: np.ndarray):
        self._reference[feature_name] = data

    def detect(self, feature_name: str, new_data: np.ndarray) -> dict:
        ref = self._reference.get(feature_name)
        if ref is None:
            raise ValueError(f"No reference for {feature_name}")
        stat, p_value = stats.ks_2samp(ref, new_data)
        return {"feature": feature_name, "ks_stat": stat,
                "p_value": p_value, "drift_detected": p_value < self.p_threshold}
