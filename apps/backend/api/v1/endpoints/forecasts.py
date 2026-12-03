import sys
from pathlib import Path
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from pydantic import BaseModel
import datetime
import random

sys.path.insert(0, str(Path(__file__).resolve().parents[4]))
from apps.backend.db.session import get_db
from database.schema.models import Region, ClimateData
from packages.ai.inference import forecast_engine

router = APIRouter()

class ForecastRequest(BaseModel):
    region_id: int
    days: int = 7

class ForecastResponse(BaseModel):
    date: datetime.date
    temperature_c: float
    rainfall_mm: float
    confidence_interval: float

@router.post("/", response_model=List[ForecastResponse])
def get_forecast(request: ForecastRequest, db: Session = Depends(get_db)):
    # 1. Fetch region
    region = db.query(Region).filter(Region.id == request.region_id).first()
    if not region:
        raise HTTPException(status_code=404, detail="Region not found")
        
    # 2. Fetch latest climate data for this region
    latest_climate = db.query(ClimateData).filter(
        ClimateData.region_id == request.region_id
    ).order_by(ClimateData.timestamp.desc()).first()
    
    if not latest_climate:
        raise HTTPException(status_code=404, detail="No historical climate data found for region")
        
    prev_temp = latest_climate.temperature_c
    prev_rain = latest_climate.rainfall_mm
    
    # 3. Generate predictions using XGBoost
    forecasts = []
    today = datetime.date.today()
    
    for i in range(request.days):
        target_date = today + datetime.timedelta(days=i)
        day_of_year = target_date.timetuple().tm_yday
        
        # Predict temperature
        pred_temp = forecast_engine.predict(
            day_of_year=day_of_year,
            region_id=request.region_id,
            prev_temp=prev_temp,
            prev_rainfall=prev_rain
        )
        
        # Simplistic rainfall model for MVP
        pred_rain = max(0, prev_rain * 0.9 + random.uniform(-2, 2))
        
        forecasts.append(ForecastResponse(
            date=target_date,
            temperature_c=round(pred_temp, 2),
            rainfall_mm=round(pred_rain, 2),
            confidence_interval=round(0.95 - (i * 0.02), 2)
        ))
        
        # Update rolling prev values for next step
        prev_temp = pred_temp
        prev_rain = pred_rain
        
    return forecasts
