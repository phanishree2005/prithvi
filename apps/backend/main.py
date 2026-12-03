from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import sys
from pathlib import Path

# Fix python path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from apps.backend.api.v1.api import api_router
from apps.backend.core.metrics import PrometheusMiddleware, metrics_endpoint

app = FastAPI(
    title="PRITHVI API",
    description="Enterprise-grade AI-powered Digital Twin platform for India's climate intelligence.",
    version="1.0.0",
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Telemetry Middleware
app.add_middleware(PrometheusMiddleware)

# API Routers
app.include_router(api_router, prefix="/api/v1")

# WebSockets
from apps.backend.api.v1.websockets import router as ws_router
app.include_router(ws_router)

@app.get("/metrics")
def get_metrics():
    return metrics_endpoint()

@app.get("/health")
def health_check():
    return {"status": "ok", "service": "PRITHVI Backend API"}

@app.get("/")
def root():
    return {"message": "Welcome to the PRITHVI Digital Twin Platform API"}
