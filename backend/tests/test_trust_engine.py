import pytest
from datetime import datetime, timedelta, timezone
from app.db.database import SessionLocal, engine, Base
from app.models.sensor import Sensor, SensorReading
from app.schemas.sensor import ReadingCreate
from app.services.trust_engine import TrustEngine

# Setup in-memory DB for tests
Base.metadata.create_all(bind=engine)

@pytest.fixture
def db():
    db = SessionLocal()
    # Clear and seed
    db.query(SensorReading).delete()
    db.query(Sensor).delete()
    
    s = Sensor(
        sensor_id="s1",
        name="Reservoir A",
        sensor_type="water_level",
        baseline_value=10.0
    )
    db.add(s)
    db.commit()
    
    yield db
    db.close()

def test_valid_reading_gets_high_trust(db):
    engine = TrustEngine(db)
    now = datetime.now(timezone.utc)
    
    res = engine.process_reading(ReadingCreate(sensor_id="s1", raw_value=10.5, timestamp=now))
    
    assert res["final_trust_score"] == 100.0
    assert res["trust_weight"] == 1.0
    assert res["trust_weighted_feature"] == 10.5
    assert res["validation_status"] == "VALID"

def test_impossible_reading_gets_low_trust(db):
    engine = TrustEngine(db)
    now = datetime.now(timezone.utc)
    
    # -5 is impossible for water level (min 0)
    res = engine.process_reading(ReadingCreate(sensor_id="s1", raw_value=-5.0, timestamp=now))
    
    assert res["c_schema"] == 0.0
    assert res["final_trust_score"] < 90.0 # Will lose 15 points immediately
    
def test_implausible_rate_of_change(db):
    engine = TrustEngine(db)
    now = datetime.now(timezone.utc)
    
    # Insert a valid baseline reading first
    reading1 = engine.process_reading(ReadingCreate(sensor_id="s1", raw_value=10.0, timestamp=now - timedelta(seconds=5)))
    db_r1 = SensorReading(**reading1)
    db.add(db_r1)
    db.commit()
    
    # 5 seconds later, it jumps 50 meters (impossible, max_roc is 15.0)
    res = engine.process_reading(ReadingCreate(sensor_id="s1", raw_value=60.0, timestamp=now))
    
    assert res["c_roc"] == 0.0
    assert res["final_trust_score"] < 80.0
    assert res["validation_status"] == "SUSPICIOUS"
    
    # Because trust is low, feature should move toward baseline (10.0) rather than being 60
    assert res["trust_weighted_feature"] < 60.0
    assert res["trust_weighted_feature"] > 10.0

def test_coordinated_flood_maintains_high_trust(db):
    engine = TrustEngine(db)
    now = datetime.now(timezone.utc)
    
    # Add a second sensor for agreement
    s2 = Sensor(sensor_id="s2", name="Rain", sensor_type="rainfall", baseline_value=0.0)
    db.add(s2)
    db.commit()
    
    # Establish baselines
    r1 = SensorReading(**engine.process_reading(ReadingCreate(sensor_id="s1", raw_value=10.0, timestamp=now - timedelta(seconds=10))))
    r2 = SensorReading(**engine.process_reading(ReadingCreate(sensor_id="s2", raw_value=0.0, timestamp=now - timedelta(seconds=10))))
    db.add_all([r1, r2])
    db.commit()
    
    # Trigger flood on s2 (fast movement)
    flood_r2_data = engine.process_reading(ReadingCreate(sensor_id="s2", raw_value=50.0, timestamp=now - timedelta(seconds=2)))
    # It might initially lose trust as an isolated event, that's fine, we save it
    db.add(SensorReading(**flood_r2_data))
    db.commit()
    
    # Trigger coordinated flood on s1 (fast movement)
    # The jump is 5.0m (within max_roc 15.0, but above warning_roc 1.5)
    # Since s2 also moved fast recently, c_agree should save it and restore c_roc
    flood_r1_data = engine.process_reading(ReadingCreate(sensor_id="s1", raw_value=15.0, timestamp=now))
    
    assert flood_r1_data["c_agree"] == 20.0
    assert flood_r1_data["c_roc"] == 25.0 # Forgiven due to agreement
    assert flood_r1_data["final_trust_score"] >= 80.0
    assert flood_r1_data["validation_status"] == "VALID"
    # Feature should remain very close to raw value
    assert flood_r1_data["trust_weighted_feature"] > 14.5

def test_critical_fault_damping(db):
    engine = TrustEngine(db)
    now = datetime.now(timezone.utc)
    
    # Add a second sensor for agreement
    s2 = Sensor(sensor_id="s2", name="Rain", sensor_type="rainfall", baseline_value=0.0)
    db.add(s2)
    db.commit()
    
    # Establish baselines
    r1 = SensorReading(**engine.process_reading(ReadingCreate(sensor_id="s1", raw_value=10.0, timestamp=now - timedelta(seconds=10))))
    r2 = SensorReading(**engine.process_reading(ReadingCreate(sensor_id="s2", raw_value=0.0, timestamp=now - timedelta(seconds=10))))
    db.add_all([r1, r2])
    db.commit()
    
    # Trigger flood on s2 (fast movement)
    flood_r2_data = engine.process_reading(ReadingCreate(sensor_id="s2", raw_value=50.0, timestamp=now - timedelta(seconds=2)))
    # It might initially lose trust as an isolated event, that's fine, we save it
    db.add(SensorReading(**flood_r2_data))
    db.commit()
    
    # Trigger coordinated flood on s1 (fast movement)
    # The jump is 5.0m (within max_roc 15.0, but above warning_roc 1.5)
    # Since s2 also moved fast recently, c_agree should save it and restore c_roc
    flood_r1_data = engine.process_reading(ReadingCreate(sensor_id="s1", raw_value=15.0, timestamp=now))
    
    assert flood_r1_data["c_agree"] == 20.0
    assert flood_r1_data["c_roc"] == 25.0 # Forgiven due to agreement
    assert flood_r1_data["final_trust_score"] >= 80.0
    assert flood_r1_data["validation_status"] == "VALID"
    # Feature should remain very close to raw value
    assert flood_r1_data["trust_weighted_feature"] > 14.5
    engine = TrustEngine(db)
    now = datetime.now(timezone.utc)
    
    # Create a history of bad readings to tank c_hist
    db.add(SensorReading(sensor_id="s1", timestamp=now - timedelta(seconds=10), raw_value=100.0, final_trust_score=10, c_schema=0, c_temporal=0, c_roc=0, c_agree=0, c_fresh=0, c_hist=0, trust_weight=0, trust_weighted_feature=10, validation_status="BAD", explanation=""))
    db.commit()
    
    res = engine.process_reading(ReadingCreate(sensor_id="s1", raw_value=999.0, timestamp=now))
    
    # With a score < 20, weight becomes 0, and feature == baseline
    assert res["final_trust_score"] <= 20.0
    assert res["trust_weight"] == 0.0
    assert res["trust_weighted_feature"] == 10.0 # Completely ignores the 999.0

