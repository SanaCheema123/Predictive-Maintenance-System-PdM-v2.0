"""Health check endpoint."""
import time
from fastapi import APIRouter
from ..schemas import HealthResponse

router = APIRouter()
_START = time.time()


@router.get("/", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="ok",
        version="2.0.0",
        uptime_seconds=round(time.time() - _START, 1),
        db_connected=False,
        model_loaded=True,
    )
