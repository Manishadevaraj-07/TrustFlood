from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from typing import List, Dict, Any
from datetime import datetime
from app.db.database import get_db
from app.models.sensor import Sensor, SensorReading
from app.schemas.sensor import SensorResponse, SensorCreate, ReadingCreate, ReadingResponse
from app.services.trust_engine import TrustEngine
from app.services.ml_inference import FloodModel
from app.schemas.sensor import PredictionResponse

router = APIRouter()

ml_model = FloodModel()

@router.get("/prediction", response_model=PredictionResponse)
def get_prediction(db: Session = Depends(get_db)):
    """
    Gathers the LATEST trust-weighted feature for all active sensors and runs ML inference.
    """
    sensors = db.query(Sensor).filter(Sensor.is_active == True).all()
    feature_dict = {}
    
    for s in sensors:
        latest = db.query(SensorReading).filter(
            SensorReading.sensor_id == s.sensor_id
        ).order_by(SensorReading.timestamp.desc()).first()
        
        if latest:
            feature_dict[s.sensor_id] = latest.trust_weighted_feature
        else:
            feature_dict[s.sensor_id] = s.baseline_value
            
    result = ml_model.predict(feature_dict)
    
    active_alerts = []
    if result["risk_level"] in ["WARNING", "SEVERE"]:
        active_alerts.append(f"Flood risk is {result['risk_level']}. Immediate attention required.")
        
    return {
        "timestamp": datetime.utcnow(),
        "risk_level": result["risk_level"],
        "confidence": result["confidence"],
        "explanation": result["explanation"],
        "active_alerts": active_alerts
    }

@router.post("/sensors", response_model=SensorResponse)
def create_sensor(sensor: SensorCreate, db: Session = Depends(get_db)):
    db_sensor = db.query(Sensor).filter(Sensor.sensor_id == sensor.sensor_id).first()
    if db_sensor:
        raise HTTPException(status_code=400, detail="Sensor ID already registered")
    
    new_sensor = Sensor(**sensor.model_dump())
    db.add(new_sensor)
    db.commit()
    db.refresh(new_sensor)
    return new_sensor

@router.post("/sensors/reset")
def reset_and_seed_database(db: Session = Depends(get_db)):
    """Deletes all data and seeds the 6 TrustFlood demo sensors."""
    # Delete all readings and sensors
    db.query(SensorReading).delete()
    db.query(Sensor).delete()
    
    demo_sensors = [
        {"sensor_id": "res_lvl_1", "name": "Main Reservoir Level", "sensor_type": "water_level", "baseline_value": 15.0},
        {"sensor_id": "dam_flow_1", "name": "Dam Outlet Flow", "sensor_type": "flow", "baseline_value": 500.0},
        {"sensor_id": "rain_1", "name": "Sector A Rain", "sensor_type": "rainfall", "baseline_value": 0.0},
        {"sensor_id": "inflow_1", "name": "Upstream Inflow", "sensor_type": "inflow", "baseline_value": 300.0},
        {"sensor_id": "downstream_1", "name": "Downstream Water Level", "sensor_type": "downstream", "baseline_value": 2.5},
        {"sensor_id": "health_node", "name": "System Health Monitor", "sensor_type": "water_level", "baseline_value": 1.0}
    ]
    
    for s_data in demo_sensors:
        db.add(Sensor(**s_data))
        
    db.commit()
    return {"status": "ok", "message": "Database reset and seeded with 6 sensors."}

@router.get("/sensors", response_model=List[SensorResponse])
def get_sensors(db: Session = Depends(get_db)):
    return db.query(Sensor).all()

@router.post("/sensors/ingest", response_model=ReadingResponse)
def ingest_reading(reading: ReadingCreate, db: Session = Depends(get_db)):
    trust_engine = TrustEngine(db)
    
    try:
        processed = trust_engine.process_reading(reading)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
        
    db_reading = SensorReading(**processed)
    db.add(db_reading)
    db.commit()
    db.refresh(db_reading)
    
    return db_reading

@router.get("/status")
def get_status(db: Session = Depends(get_db)):
    """Returns the latest reading and recent history for all active sensors."""
    sensors = db.query(Sensor).filter(Sensor.is_active == True).all()
    status = []
    
    for s in sensors:
        readings = db.query(SensorReading).filter(
            SensorReading.sensor_id == s.sensor_id
        ).order_by(SensorReading.timestamp.desc()).limit(20).all()
        
        # We always want to return the sensor, even if it has no readings yet (just use baseline)
        if readings:
            latest = readings[0]
            # Reverse to chronological order for charts
            history = [{"timestamp": r.timestamp, "raw": r.raw_value, "feature": r.trust_weighted_feature, "trust": r.final_trust_score} for r in reversed(readings)]
            
            status.append({
                "sensor": s.name,
                "sensor_id": s.sensor_id,
                "type": s.sensor_type,
                "raw_value": latest.raw_value,
                "feature_value": latest.trust_weighted_feature,
                "trust_score": latest.final_trust_score,
                "status": latest.validation_status,
                "explanation": latest.explanation,
                "history": history
            })
        else:
            status.append({
                "sensor": s.name,
                "sensor_id": s.sensor_id,
                "type": s.sensor_type,
                "raw_value": s.baseline_value,
                "feature_value": s.baseline_value,
                "trust_score": 100.0,
                "status": "INITIALIZED",
                "explanation": "No readings yet.",
                "history": []
            })
            
    return {"sensors": status}
