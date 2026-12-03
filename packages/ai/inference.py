import joblib
import pandas as pd
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class ForecastModel:
    def __init__(self):
        self.model = None
        self._load_model()

    def _load_model(self):
        model_path = Path(__file__).parent / "artifacts" / "xgboost_baseline.joblib"
        try:
            self.model = joblib.load(model_path)
            logger.info(f"Loaded XGBoost baseline model from {model_path}")
        except FileNotFoundError:
            logger.warning(f"Model not found at {model_path}. Please run trainer.py first.")
    
    def predict(self, day_of_year: int, region_id: int, prev_temp: float, prev_rainfall: float) -> float:
        """Predict temperature for a given day."""
        if self.model is None:
            # Fallback for MVP if model isn't trained
            return 30.0
        
        df = pd.DataFrame({
            'day_of_year': [day_of_year],
            'region_id': [region_id],
            'prev_temp_c': [prev_temp],
            'prev_rainfall_mm': [prev_rainfall]
        })
        
        prediction = self.model.predict(df)
        return float(prediction[0])

# Singleton instance
forecast_engine = ForecastModel()
