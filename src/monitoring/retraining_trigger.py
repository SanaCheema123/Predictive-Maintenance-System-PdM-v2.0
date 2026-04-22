"""Automated retraining trigger."""
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class RetrainingTrigger:
    def __init__(self, drift_threshold: int = 3, accuracy_drop_threshold: float = 0.05):
        self.drift_threshold = drift_threshold
        self.accuracy_drop = accuracy_drop_threshold
        self._drift_count = 0
        self._baseline_accuracy = None

    def register_drift(self, feature: str):
        self._drift_count += 1
        logger.warning(f"Drift on {feature} ({self._drift_count}/{self.drift_threshold})")
        if self._drift_count >= self.drift_threshold:
            self._trigger("drift")

    def register_accuracy(self, current: float):
        if self._baseline_accuracy is None:
            self._baseline_accuracy = current
            return
        if self._baseline_accuracy - current >= self.accuracy_drop:
            self._trigger("accuracy_drop")

    def _trigger(self, reason: str):
        logger.critical(f"RETRAINING TRIGGERED — {reason} at {datetime.utcnow()}")
        self._drift_count = 0
