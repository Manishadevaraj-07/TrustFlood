import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.db.database import engine, Base, SessionLocal
from app.models.sensor import Sensor

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    s = Sensor(sensor_id="res_lvl_1", name="Res 1", sensor_type="water_level", baseline_value=15.0)
    db.add(s)
    db.commit()
    db.close()

def test_api_reset_and_seed():
    res = client.post("/api/v1/sensors/reset")
    assert res.status_code == 200
    
    # Verify 6 sensors were created
    res = client.get("/api/v1/sensors")
    assert res.status_code == 200
    assert len(res.json()) == 6

def test_api_create_sensor():
    client.post("/api/v1/sensors/reset") # start clean
    
    res = client.post("/api/v1/sensors", json={
        "sensor_id": "test_s1",
        "name": "Test Sensor",
        "sensor_type": "water_level",
        "baseline_value": 10.5
    })
    
    assert res.status_code == 200
    data = res.json()
    assert data["sensor_id"] == "test_s1"
    assert data["baseline_value"] == 10.5

def test_api_ingest_normal():
    # Setup baseline using reset
    client.post("/api/v1/sensors/reset")
    res = client.post("/api/v1/sensors/ingest", json={
        "sensor_id": "res_lvl_1",
        "raw_value": 15.5
    })
    assert res.status_code == 200
    data = res.json()
    assert data["final_trust_score"] == 100.0
    assert data["validation_status"] == "VALID"
    assert data["trust_weighted_feature"] == 15.5

def test_api_ingest_spike():
    # Setup baseline
    client.post("/api/v1/sensors/reset")
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "res_lvl_1", "raw_value": 15.0})
    
    # Inject impossible spike
    res = client.post("/api/v1/sensors/ingest", json={
        "sensor_id": "res_lvl_1",
        "raw_value": 85.0
    })
    assert res.status_code == 200
    data = res.json()
    assert data["final_trust_score"] < 80.0
    assert data["c_roc"] == 0.0
    assert data["validation_status"] == "SUSPICIOUS"
    
    # Feature should be pulled down towards baseline (15.0)
    assert data["trust_weighted_feature"] < 85.0

def test_api_prediction_normal():
    # Setup clean db
    client.post("/api/v1/sensors/reset")
    
    # Ingest a set of normal readings
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "res_lvl_1", "raw_value": 15.0})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "dam_flow_1", "raw_value": 500.0})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "rain_1", "raw_value": 0.0})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "inflow_1", "raw_value": 300.0})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "downstream_1", "raw_value": 2.5})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "health_node", "raw_value": 1.0})
    
    # Get Prediction
    res = client.get("/api/v1/prediction")
    assert res.status_code == 200
    data = res.json()
    assert data["risk_level"] == "NORMAL"
    assert data["confidence"] > 80.0

def test_api_prediction_real_flood():
    # Setup clean db
    client.post("/api/v1/sensors/reset")
    
    # Establish a baseline reading for all sensors slightly in the past
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "res_lvl_1", "raw_value": 15.0})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "dam_flow_1", "raw_value": 500.0})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "rain_1", "raw_value": 0.0})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "inflow_1", "raw_value": 300.0})
    
    # Trigger a massive, but physically possible, coordinated flood event
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "rain_1", "raw_value": 80.0})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "inflow_1", "raw_value": 1200.0})
    res_flood = client.post("/api/v1/sensors/ingest", json={"sensor_id": "res_lvl_1", "raw_value": 24.0})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "dam_flow_1", "raw_value": 1500.0})
    
    assert res_flood.status_code == 200
    flood_data = res_flood.json()
    
    # Trust should remain HIGH because multiple sensors are alarming simultaneously (Agreement)
    assert flood_data["final_trust_score"] >= 80.0
    
    # Get Prediction
    res = client.get("/api/v1/prediction")
    assert res.status_code == 200
    data = res.json()
    
    # The Prediction MUST be WARNING or SEVERE
    assert data["risk_level"] in ["WARNING", "SEVERE"]

def test_api_prediction_with_faulty_sensor():
    # Setup clean db
    client.post("/api/v1/sensors/reset")
    
    # Send normal readings for all except res_lvl_1
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "dam_flow_1", "raw_value": 500.0})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "rain_1", "raw_value": 0.0})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "inflow_1", "raw_value": 300.0})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "downstream_1", "raw_value": 2.5})
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "health_node", "raw_value": 1.0})
    
    # Inject an IMPOSSIBLE SPIKE into the reservoir level (e.g. 500m)
    # Ensure there is a baseline history so the ROC triggers
    client.post("/api/v1/sensors/ingest", json={"sensor_id": "res_lvl_1", "raw_value": 15.0})
    
    # A standard ML model would classify this as SEVERE flooding.
    res_spike = client.post("/api/v1/sensors/ingest", json={"sensor_id": "res_lvl_1", "raw_value": 500.0})
    assert res_spike.status_code == 200
    spike_data = res_spike.json()
    assert spike_data["final_trust_score"] < 80.0  # Trust plummeted
    
    # Get Prediction - the Trust Engine should have damped the 500 down to the 15.0 baseline
    res = client.get("/api/v1/prediction")
    assert res.status_code == 200
    data = res.json()
    
    # The Prediction MUST remain NORMAL because the faulty sensor was untrusted
    assert data["risk_level"] in ["NORMAL", "WATCH"]
