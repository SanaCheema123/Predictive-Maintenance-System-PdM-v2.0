"""Pydantic request/response schemas — v2."""
from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional


class SensorWindowRequest(BaseModel):
    machine_id: str = Field(..., pattern=r"^M-\d{3}$", examples=["M-001"])
    sensor_readings: list[float] = Field(..., min_length=100, max_length=10000)
    sampling_rate_hz: float = Field(default=1000.0, gt=0)

    @field_validator("sensor_readings")
    @classmethod
    def check_no_nans(cls, v):
        import math
        if any(math.isnan(x) or math.isinf(x) for x in v):
            raise ValueError("sensor_readings must not contain NaN or Inf values")
        return v


class AnomalyResponse(BaseModel):
    machine_id: str
    anomaly_score: float
    is_anomaly: bool
    threshold: float = 0.25
    timestamp: datetime


class FaultResponse(BaseModel):
    machine_id: str
    fault_class: str
    confidence: float
    probabilities: dict[str, float]
    timestamp: datetime


class RULResponse(BaseModel):
    machine_id: str
    rul_days: float
    confidence_interval_lower: float
    confidence_interval_upper: float
    timestamp: datetime


class AlertResponse(BaseModel):
    id: str
    machine_id: str
    level: str  # critical | warning | info
    message: str
    created_at: datetime
    acknowledged: bool = False


class AlertAckRequest(BaseModel):
    alert_id: str


class HealthResponse(BaseModel):
    status: str
    version: str
    uptime_seconds: Optional[float] = None
    db_connected: bool = False
    model_loaded: bool = True
