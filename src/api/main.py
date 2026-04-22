"""
Predictive Maintenance System — FastAPI Backend
Serves the HTML dashboard + REST API for predictions
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path

from .routes import predict, health, alerts

BASE_DIR = Path(__file__).resolve().parent.parent  # /dashboard

app = FastAPI(
    title="Predictive Maintenance API",
    description="Real-time failure prediction for manufacturing equipment",
    version="2.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Mount static assets ---
STATIC_DIR = BASE_DIR / "dashboard" / "static"
TEMPLATE_DIR = BASE_DIR / "dashboard" / "templates"

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# --- API Routes ---
app.include_router(health.router, prefix="/health", tags=["Health"])
app.include_router(predict.router, prefix="/predict", tags=["Predictions"])
app.include_router(alerts.router, prefix="/alerts", tags=["Alerts"])

# --- Serve Dashboard ---
@app.get("/", response_class=FileResponse)
async def dashboard():
    index = TEMPLATE_DIR / "index.html"
    if not index.exists():
        raise HTTPException(404, "Dashboard not found. Ensure dashboard/templates/index.html exists.")
    return FileResponse(str(index))

@app.get("/api")
def api_root():
    return {
        "service": "Predictive Maintenance API",
        "version": "2.0.0",
        "status": "running",
        "docs": "/api/docs",
    }
