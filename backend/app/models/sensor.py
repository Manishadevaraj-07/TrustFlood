from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from app.db.database import Base

class Sensor(Base):
    __tablename__ = "sensors"

    id = Column(Integer, primary_key=True, index=True)
    sensor_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    sensor_type = Column(String, nullable=False) # e.g., 'water_level', 'rainfall', 'flow'
    baseline_value = Column(Float, nullable=False)
    location_lat = Column(Float, nullable=True)
    location_lon = Column(Float, nullable=True)
    is_active = Column(Boolean, default=True)

class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)
    sensor_id = Column(String, ForeignKey("sensors.sensor_id"), index=True, nullable=False)
    timestamp = Column(DateTime(timezone=True), index=True)
    
    # Raw Data
    raw_value = Column(Float, nullable=False)
    
    # Trust Components
    c_schema = Column(Float, nullable=False)
    c_temporal = Column(Float, nullable=False)
    c_roc = Column(Float, nullable=False)
    c_agree = Column(Float, nullable=False)
    c_fresh = Column(Float, nullable=False)
    c_hist = Column(Float, nullable=False)
    
    # Final Calculated Trust & Feature
    final_trust_score = Column(Float, nullable=False)
    trust_weight = Column(Float, nullable=False)
    trust_weighted_feature = Column(Float, nullable=False)
    
    # Explanation
    validation_status = Column(String, nullable=False)
    explanation = Column(String, nullable=False)
