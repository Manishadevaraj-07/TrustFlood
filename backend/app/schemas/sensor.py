from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List

# --- Sensor Schemas ---

class SensorBase(BaseModel):
    sensor_id: str = Field(..., description="Unique identifier for the sensor")
    name: str = Field(..., description="Human readable name")
    sensor_type: str = Field(..., description="Type of sensor (water_level, rainfall, flow, inflow, downstream)")
    baseline_value: float = Field(..., description="Known safe historical average for this sensor")
    location_lat: Optional[float] = None
    location_lon: Optional[float] = None
    is_active: bool = True

class SensorCreate(SensorBase):
    pass

class SensorResponse(SensorBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

# --- Reading Schemas ---

class ReadingCreate(BaseModel):
    sensor_id: str = Field(..., description="Unique identifier for the sensor")
    raw_value: float = Field(..., description="The raw value read from the sensor")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Time the reading was taken")

class ReadingResponse(BaseModel):
    id: int
    sensor_id: str
    timestamp: datetime
    raw_value: float
    
    # Trust Math
    c_schema: float
    c_temporal: float
    c_roc: float
    c_agree: float
    c_fresh: float
    c_hist: float
    final_trust_score: float
    trust_weight: float
    trust_weighted_feature: float
    
    validation_status: str
    explanation: str

    model_config = ConfigDict(from_attributes=True)

# --- ML/Prediction Schemas ---

class PredictionResponse(BaseModel):
    timestamp: datetime
    risk_level: str = Field(..., description="Normal, Watch, Warning, Severe")
    confidence: float = Field(..., description="Model confidence 0-100%")
    explanation: str = Field(..., description="Human readable explanation of the top factors")
    active_alerts: List[str] = []
