"""Alerts endpoints."""
from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta
from ..schemas import AlertResponse, AlertAckRequest
import uuid

router = APIRouter()

# In-memory store (replace with DB in production)
_ALERTS: list[dict] = [
    {
        "id": "a1",
        "machine_id": "M-007",
        "level": "critical",
        "message": "Bearing fault probability exceeded 85%",
        "created_at": datetime.utcnow() - timedelta(minutes=2),
        "acknowledged": False,
    },
    {
        "id": "a2",
        "machine_id": "M-012",
        "level": "warning",
        "message": "RUL dropped below 14 days — schedule maintenance",
        "created_at": datetime.utcnow() - timedelta(minutes=18),
        "acknowledged": False,
    },
    {
        "id": "a3",
        "machine_id": "M-019",
        "level": "warning",
        "message": "Anomaly score above threshold for 15+ consecutive windows",
        "created_at": datetime.utcnow() - timedelta(hours=1),
        "acknowledged": False,
    },
]


@router.get("/", response_model=list[AlertResponse])
async def list_alerts(acknowledged: bool | None = None):
    alerts = _ALERTS
    if acknowledged is not None:
        alerts = [a for a in alerts if a["acknowledged"] == acknowledged]
    return [AlertResponse(**a) for a in alerts]


@router.post("/{alert_id}/acknowledge", response_model=AlertResponse)
async def acknowledge_alert(alert_id: str):
    for a in _ALERTS:
        if a["id"] == alert_id:
            a["acknowledged"] = True
            return AlertResponse(**a)
    raise HTTPException(404, f"Alert {alert_id} not found")


@router.post("/", response_model=AlertResponse)
async def create_alert(machine_id: str, level: str, message: str):
    alert = {
        "id": str(uuid.uuid4())[:8],
        "machine_id": machine_id,
        "level": level,
        "message": message,
        "created_at": datetime.utcnow(),
        "acknowledged": False,
    }
    _ALERTS.append(alert)
    return AlertResponse(**alert)
