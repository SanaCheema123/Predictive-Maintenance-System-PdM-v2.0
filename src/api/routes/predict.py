"""Prediction endpoints."""
import numpy as np
from fastapi import APIRouter
from datetime import datetime
from ..schemas import SensorWindowRequest, AnomalyResponse, FaultResponse, RULResponse

router = APIRouter()

FAULT_CLASSES = ["normal", "bearing", "gearbox", "rotor", "stator", "imbalance"]
ANOMALY_THRESHOLD = 0.25


def _compute_anomaly_score(readings: list[float]) -> float:
    """Simple statistical anomaly proxy (replace with LSTM autoencoder in production)."""
    arr = np.array(readings)
    z_scores = np.abs((arr - arr.mean()) / (arr.std() + 1e-9))
    return float(np.percentile(z_scores, 95) / 10.0)  # normalised 0-1


def _compute_fault_probs(readings: list[float]) -> dict[str, float]:
    """Heuristic fault probability proxy."""
    arr = np.array(readings)
    rms = float(np.sqrt(np.mean(arr ** 2)))
    crest = float(np.max(np.abs(arr)) / (rms + 1e-9))

    if crest > 4.0:
        raw = [0.1, 0.6, 0.15, 0.05, 0.05, 0.05]
    elif rms > 2.5:
        raw = [0.2, 0.1, 0.5, 0.1, 0.05, 0.05]
    else:
        raw = [0.94, 0.02, 0.02, 0.01, 0.005, 0.005]

    total = sum(raw)
    return {cls: round(v / total, 4) for cls, v in zip(FAULT_CLASSES, raw)}


def _compute_rul(readings: list[float]) -> tuple[float, float, float]:
    """Simple RUL proxy based on signal energy."""
    arr = np.array(readings)
    energy = float(np.mean(arr ** 2))
    # Inverse relationship: more energy → less remaining life
    rul = max(1.0, 60.0 - energy * 10.0)
    ci_range = rul * 0.15
    return round(rul, 1), round(rul - ci_range, 1), round(rul + ci_range, 1)


@router.post("/anomaly", response_model=AnomalyResponse)
async def predict_anomaly(request: SensorWindowRequest):
    score = _compute_anomaly_score(request.sensor_readings)
    return AnomalyResponse(
        machine_id=request.machine_id,
        anomaly_score=round(score, 4),
        is_anomaly=score > ANOMALY_THRESHOLD,
        threshold=ANOMALY_THRESHOLD,
        timestamp=datetime.utcnow(),
    )


@router.post("/fault", response_model=FaultResponse)
async def predict_fault(request: SensorWindowRequest):
    probs = _compute_fault_probs(request.sensor_readings)
    fault_class = max(probs, key=probs.get)
    return FaultResponse(
        machine_id=request.machine_id,
        fault_class=fault_class,
        confidence=probs[fault_class],
        probabilities=probs,
        timestamp=datetime.utcnow(),
    )


@router.post("/rul", response_model=RULResponse)
async def predict_rul(request: SensorWindowRequest):
    rul, low, high = _compute_rul(request.sensor_readings)
    return RULResponse(
        machine_id=request.machine_id,
        rul_days=rul,
        confidence_interval_lower=low,
        confidence_interval_upper=high,
        timestamp=datetime.utcnow(),
    )
