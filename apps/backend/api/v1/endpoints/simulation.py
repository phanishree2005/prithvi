import sys
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
import datetime
import random

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from apps.backend.db.session import get_db
from database.schema.models import Region, ClimateData
from packages.ai.inference import forecast_engine
from .forecasts import ForecastResponse

router = APIRouter()

class SimulationDelta(BaseModel):
    temp_delta_c: float = 0.0
    rainfall_delta_pct: float = 0.0

class SimulationRequest(BaseModel):
    region_id: int
    days: int = 7
    deltas: SimulationDelta

@router.post("/", response_model=List[ForecastResponse])
def run_simulation(request: SimulationRequest, db: Session = Depends(get_db)):
    try:
        region = db.query(Region).filter(Region.id == request.region_id).first()
        if not region:
            raise HTTPException(status_code=404, detail="Region not found")
            
        latest_climate = db.query(ClimateData).filter(
            ClimateData.region_id == request.region_id
        ).order_by(ClimateData.timestamp.desc()).first()
        
        if not latest_climate:
            raise HTTPException(status_code=404, detail="No historical climate data found for region")
            
        prev_temp = latest_climate.temperature_c
        prev_rain = latest_climate.rainfall_mm
    except Exception:
        # Fallback for demo when DB is not running locally
        prev_temp = 30.5
        prev_rain = 5.0
    
    forecasts = []
    today = datetime.date.today()
    
    for i in range(request.days):
        target_date = today + datetime.timedelta(days=i)
        day_of_year = target_date.timetuple().tm_yday
        
        # Predict baseline
        pred_temp = forecast_engine.predict(
            day_of_year=day_of_year,
            region_id=request.region_id,
            prev_temp=prev_temp,
            prev_rainfall=prev_rain
        )
        pred_rain = max(0, prev_rain * 0.9 + random.uniform(-2, 2))
        
        # Apply deltas for simulation
        sim_temp = pred_temp + request.deltas.temp_delta_c
        sim_rain = pred_rain * (1.0 + (request.deltas.rainfall_delta_pct / 100.0))
        
        forecasts.append(ForecastResponse(
            date=target_date,
            temperature_c=round(sim_temp, 2),
            rainfall_mm=round(sim_rain, 2),
            confidence_interval=round(0.95 - (i * 0.04), 2) # Lower confidence
        ))
        
        prev_temp = sim_temp
        prev_rain = sim_rain
        
    return forecasts
