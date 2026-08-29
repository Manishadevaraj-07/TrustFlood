import subprocess
import time
import requests
import sys
import os

print("Starting backend...")
backend_proc = subprocess.Popen(
    [sys.executable, "-m", "uvicorn", "app.main:app", "--port", "8000"],
    cwd=os.path.join(os.getcwd(), "backend")
)

print("Starting frontend...")
frontend_proc = subprocess.Popen(
    ["npm", "run", "dev"],
    cwd=os.path.join(os.getcwd(), "frontend"),
    shell=True
)

try:
    print("Waiting for servers to start...")
    time.sleep(5)
    
    # 3. Verify Dashboard loads
    print("Fetching Frontend...")
    res = requests.get("http://localhost:3000/", timeout=5)
    if res.status_code == 200 and "TrustFlood" in res.text:
        print("[OK] Frontend served successfully.")
    else:
        print("[FAIL] Frontend failed to serve.")
        
    # 4 & 7. Test Reset Baseline
    print("Testing Reset Baseline...")
    res = requests.post("http://127.0.0.1:8000/api/v1/sensors/reset", timeout=5)
    if res.status_code == 200:
        print("[OK] Reset baseline successful.")
        
    # 5. Verify 6 sensors appear
    print("Testing Status Endpoint...")
    res = requests.get("http://127.0.0.1:8000/api/v1/status", timeout=5)
    data = res.json()
    if len(data["sensors"]) == 6:
        print("[OK] 6 sensors verified.")
    else:
        print("[FAIL] Expected 6 sensors, got", len(data["sensors"]))

    # 6. Verify ML Prediction
    print("Testing ML Prediction Endpoint...")
    res = requests.get("http://127.0.0.1:8000/api/v1/prediction", timeout=5)
    pred = res.json()
    if "risk_level" in pred and "confidence" in pred:
        print(f"[OK] Prediction works: {pred['risk_level']} ({pred['confidence']:.1f}%)")

    # 8. Test Send Normal Tick
    print("Testing Send Normal Tick...")
    res = requests.post("http://127.0.0.1:8000/api/v1/sensors/ingest", json={"sensor_id": "res_lvl_1", "raw_value": 15.5}, timeout=5)
    if res.status_code == 200:
        print("[OK] Normal tick accepted.")

    # 9. Test Break Sensor
    print("Testing Break Sensor (Fault Injection)...")
    res = requests.post("http://127.0.0.1:8000/api/v1/sensors/ingest", json={"sensor_id": "res_lvl_1", "raw_value": 800.0}, timeout=5)
    fault_data = res.json()
    if fault_data["final_trust_score"] < 20 and fault_data["validation_status"] == "CRITICAL_FAULT":
        print(f"[OK] Break sensor detected. Trust plummeted to {fault_data['final_trust_score']:.1f}.")
    else:
        print("[FAIL] Break sensor not handled correctly.")
        
    pred2 = requests.get("http://127.0.0.1:8000/api/v1/prediction", timeout=5).json()
    print(f"[INFO] Prediction after broken sensor: {pred2['risk_level']}")

    # 10. Test Trigger Real Flood
    print("Testing Trigger Real Flood...")
    # Seed baseline again so it's a realistic jump not from 800
    requests.post("http://127.0.0.1:8000/api/v1/sensors/ingest", json={"sensor_id": "res_lvl_1", "raw_value": 15.0}, timeout=5)
    requests.post("http://127.0.0.1:8000/api/v1/sensors/ingest", json={"sensor_id": "rain_1", "raw_value": 0.0}, timeout=5)
    
    requests.post("http://127.0.0.1:8000/api/v1/sensors/ingest", json={"sensor_id": "rain_1", "raw_value": 120.0}, timeout=5)
    requests.post("http://127.0.0.1:8000/api/v1/sensors/ingest", json={"sensor_id": "inflow_1", "raw_value": 2000.0}, timeout=5)
    requests.post("http://127.0.0.1:8000/api/v1/sensors/ingest", json={"sensor_id": "res_lvl_1", "raw_value": 26.0}, timeout=5)
    requests.post("http://127.0.0.1:8000/api/v1/sensors/ingest", json={"sensor_id": "dam_flow_1", "raw_value": 2500.0}, timeout=5)
    
    pred3 = requests.get("http://127.0.0.1:8000/api/v1/prediction", timeout=5).json()
    if pred3["risk_level"] in ["WARNING", "SEVERE"]:
        print(f"[OK] Real flood triggered correctly. Risk Level: {pred3['risk_level']}")
    else:
        print(f"[FAIL] Real flood not detected. Risk Level: {pred3['risk_level']}")

finally:
    print("Shutting down servers...")
    backend_proc.terminate()
    if os.name == 'nt':
        os.system(f"taskkill /F /T /PID {frontend_proc.pid}")
    else:
        frontend_proc.terminate()
    print("Done.")
