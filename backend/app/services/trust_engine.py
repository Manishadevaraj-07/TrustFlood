from sqlalchemy.orm import Session
from datetime import datetime, timedelta, timezone
import math
from app.models.sensor import Sensor, SensorReading
from app.schemas.sensor import ReadingCreate

class TrustEngine:
    """
    Calculates the Trust Score and Trust-Weighted Feature for a given sensor reading.
    
    Trust Score Components (Sum to 100):
    1. Schema/Range Validity (15)
    2. Temporal Consistency/Jitter (15)
    3. Rate-of-Change Plausibility (25)
    4. Cross-sensor Agreement (20)
    5. Freshness/Staleness (15)
    6. Historical Reliability (10)
    
    Trust Weighting Formula:
    w = max(0, (final_trust_score - 20) / 80)  # Drops to 0 if trust <= 20
    V_feature = (w * V_raw) + ((1 - w) * V_baseline)
    """
    
    def __init__(self, db: Session):
        self.db = db
        
        # Sensor specific physical limits for validation
        self.limits = {
            "water_level": {"min": 0, "max": 150, "warning_roc": 1.5, "max_roc": 15.0},      # meters
            "rainfall": {"min": 0, "max": 400, "warning_roc": 10.0, "max_roc": 200.0},        # mm/h (increased max to allow demo extreme floods)
            "flow": {"min": 0, "max": 15000, "warning_roc": 200.0, "max_roc": 3000.0},        # m^3/s
            "inflow": {"min": 0, "max": 15000, "warning_roc": 200.0, "max_roc": 3000.0},      # m^3/s
            "downstream": {"min": 0, "max": 20, "warning_roc": 1.0, "max_roc": 5.0},        # meters
        }

    def process_reading(self, reading: ReadingCreate) -> dict:
        sensor = self.db.query(Sensor).filter(Sensor.sensor_id == reading.sensor_id).first()
        if not sensor:
            raise ValueError(f"Sensor {reading.sensor_id} not found")

        # Get recent history (up to 5 readings)
        recent = self.db.query(SensorReading).filter(
            SensorReading.sensor_id == sensor.sensor_id
        ).order_by(SensorReading.timestamp.desc()).limit(5).all()

        v_raw = reading.raw_value
        now = reading.timestamp.replace(tzinfo=timezone.utc) if reading.timestamp.tzinfo is None else reading.timestamp

        # 1. Schema/Range Validity (max 15)
        c_schema = 15.0
        limits = self.limits.get(sensor.sensor_type, {"min": 0, "max": 1000, "max_roc": 100})
        if v_raw < limits["min"] or v_raw > limits["max"]:
            c_schema = 0.0

        # 2. Freshness / Staleness (max 15)
        # Assuming expected polling is every 5-10 seconds for demo.
        c_fresh = 15.0
        if recent:
            last_time = recent[0].timestamp.replace(tzinfo=timezone.utc) if recent[0].timestamp.tzinfo is None else recent[0].timestamp
            time_diff = (now - last_time).total_seconds()
            if time_diff > 30:
                c_fresh = 0.0 # Missed multiple beats
            elif time_diff > 15:
                c_fresh = 5.0 # Missed a beat
        
        # 3. Rate of Change Plausibility (max 25)
        c_roc = 25.0
        if recent and c_fresh > 0:
            v_prev = recent[0].raw_value
            delta = abs(v_raw - v_prev)
            if delta > limits["max_roc"]:
                c_roc = 0.0
                c_schema = 0.0 # Extreme ROC also invalidates the immediate schema trust
            elif delta > limits.get("warning_roc", limits["max_roc"] * 0.5):
                c_roc = 10.0
        
        # 4. Temporal Consistency / Jitter (max 15)
        c_temporal = 15.0
        if len(recent) >= 3:
            # If direction reverses sharply multiple times, it's jitter
            dirs = [recent[i].raw_value - recent[i+1].raw_value for i in range(2)]
            if dirs[0] * dirs[1] < 0 and abs(dirs[0]) > limits["max_roc"]*0.1: 
                 c_temporal = 5.0 # High jitter
                 
        if c_schema == 0.0 and c_roc == 0.0:
            c_temporal = 0.0 # Complete physical violation overrides consistency

        # 5. Cross-Sensor Agreement (max 20)
        c_agree = 20.0
        
        # In a real system we'd compare correlated sensors using a time window.
        # For this demo, we check if multiple sensors are reporting elevated/warning ROC simultaneously
        # in the last 15 seconds. If this sensor is moving fast (warning_roc) but others are quiet, 
        # it's an outlier. If multiple are moving fast, it's a real event (high agreement).
        
        if c_roc < 25.0 and c_roc > 0:
            # It's moving suspiciously fast. Let's see if it's isolated.
            time_threshold = now - timedelta(seconds=15)
            # Find other sensors that have moved fast recently
            # We approximate this by looking for readings from OTHER sensors with lowered c_roc
            other_active_events = self.db.query(SensorReading).filter(
                SensorReading.sensor_id != sensor.sensor_id,
                SensorReading.timestamp >= time_threshold,
                SensorReading.c_roc < 25.0
            ).count()
            
            if other_active_events == 0:
                 # Isolated fast movement = low agreement
                 c_agree = 5.0
            else:
                 # Corroborated fast movement = high agreement! It's a real flood.
                 c_agree = 20.0
                 c_roc = 25.0 # Forgive the ROC penalty because neighbors confirm it's real
                 
        elif c_roc == 0:
             # Impossible ROC is always isolated/impossible
             c_agree = 0.0

        # 6. Historical Reliability (max 10)
        c_hist = 10.0
        if len(recent) > 0:
            avg_recent_trust = sum(r.final_trust_score for r in recent) / len(recent)
            if avg_recent_trust < 50:
                c_hist = 0.0
            elif avg_recent_trust < 80:
                c_hist = 5.0

        # Calculate Final Trust (0 - 100)
        raw_trust = c_schema + c_fresh + c_roc + c_temporal + c_agree + c_hist
        
        # Smoothing (70% new, 30% old) - only if we have history and didn't completely tank schema
        if recent and c_schema > 0:
            final_trust = (0.7 * raw_trust) + (0.3 * recent[0].final_trust_score)
        else:
            final_trust = raw_trust
            
        final_trust = max(0.0, min(100.0, final_trust))

        # Status and Explanation
        validation_status = "VALID"
        explanation = "Reading is physically plausible and consistent."
        
        if final_trust < 20:
            validation_status = "CRITICAL_FAULT"
            explanation = "Sensor declared faulty. Feature heavily damped."
        elif final_trust < 80:
            validation_status = "SUSPICIOUS"
            reasons = []
            if c_schema == 0: reasons.append("Out of absolute bounds")
            if c_roc == 0: reasons.append("Impossible rate of change")
            if c_fresh == 0: reasons.append("Stale data")
            if c_temporal < 10: reasons.append("High jitter")
            explanation = f"Low trust: {', '.join(reasons)}"

        # Trust Weighting for Feature
        # w = 1.0 at trust=100, drops linearly to 0.0 at trust=20
        if final_trust <= 20:
            w = 0.0
        else:
            w = (final_trust - 20) / 80.0
            
        w = max(0.0, min(1.0, w))

        v_feature = (w * v_raw) + ((1 - w) * sensor.baseline_value)
            
        return {
            "sensor_id": sensor.sensor_id,
            "timestamp": now,
            "raw_value": v_raw,
            "c_schema": c_schema,
            "c_temporal": c_temporal,
            "c_roc": c_roc,
            "c_agree": c_agree,
            "c_fresh": c_fresh,
            "c_hist": c_hist,
            "final_trust_score": final_trust,
            "trust_weight": w,
            "trust_weighted_feature": v_feature,
            "validation_status": validation_status,
            "explanation": explanation
        }
