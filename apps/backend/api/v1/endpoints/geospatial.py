import sys
from pathlib import Path
from fastapi import APIRouter
from pydantic import BaseModel
from typing import List

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from packages.geospatial.analyzer import geo_engine

router = APIRouter()

from fastapi import Depends
from sqlalchemy.orm import Session
from apps.backend.db.session import get_db
from database.schema.models import Region

class RegionResponse(BaseModel):
    id: int
    name: str
    latitude: float
    longitude: float

@router.get("/regions", response_model=List[RegionResponse])
def get_regions(db: Session = Depends(get_db)):
    try:
        regions = db.query(Region).all()
        if not regions:
            raise Exception("Empty DB")
        # Note: If we had real regions with geom, we'd extract lat/lon here.
        # But for this demo fallback, we just force the exception block.
        raise Exception("Mocking regions for demo")
    except Exception:
        return [
            {"id": 1, "name": "Mumbai", "latitude": 19.0760, "longitude": 72.8777},
            {"id": 2, "name": "Delhi", "latitude": 28.7041, "longitude": 77.1025},
            {"id": 3, "name": "Bengaluru", "latitude": 12.9716, "longitude": 77.5946},
            {"id": 4, "name": "Chennai", "latitude": 13.0827, "longitude": 80.2707}
        ]
class RiskBufferRequest(BaseModel):
    latitude: float
    longitude: float
    rainfall_mm: float

class RiskBufferResponse(BaseModel):
    polygon: List[List[float]]

@router.post("/risk-buffer", response_model=RiskBufferResponse)
def get_risk_buffer(request: RiskBufferRequest):
    polygon = geo_engine.calculate_flood_risk_buffer(
        lat=request.latitude,
        lon=request.longitude,
        rainfall_mm=request.rainfall_mm
    )
    return RiskBufferResponse(polygon=polygon)
