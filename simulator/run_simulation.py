import time
import requests
import random
from datetime import datetime, timezone
import sys

API_URL = "http://127.0.0.1:8000/api/v1"

def setup_sensors():
    print("Resetting database and seeding sensors...")
    try:
        res = requests.post(f"{API_URL}/sensors/reset")
        if res.status_code == 200:
            print("Database seeded successfully.")
        else:
            print("Failed to seed database:", res.text)
    except Exception as e:
        print("API not reachable for setup:", e)

class Simulator:
    def __init__(self):
        # Fetch the active sensors from the API to initialize state
        self.sensors = []
        try:
            res = requests.get(f"{API_URL}/sensors")
            if res.status_code == 200:
                self.sensors = res.json()
        except:
            print("Warning: Could not fetch sensors. Ensure backend is running.")
            
        self.state = {s["sensor_id"]: s["baseline_value"] for s in self.sensors}
        self.fault_mode = None
        self.fault_target = None
        
    def generate_reading(self, sensor):
        sid = sensor["sensor_id"]
        base = sensor["baseline_value"]
        stype = sensor["sensor_type"]
        
        # Normal drift based on sensor type
        if stype == "water_level" or stype == "downstream":
            drift = random.uniform(-0.1, 0.1)
        elif stype == "rainfall":
            drift = random.uniform(-2.0, 2.0)
            self.state[sid] = max(0, self.state[sid] + drift) # Rain can easily go to 0
        else: # flow / inflow
            drift = random.uniform(-10.0, 10.0)
            
        self.state[sid] = max(0, self.state[sid] + drift)
        val = self.state[sid]
        
        # Apply Faults
        if self.fault_mode and self.fault_target == sid:
            if self.fault_mode == "spike":
                val += (base * 5) # massive impossible jump
            elif self.fault_mode == "stuck":
                val = base # never moves
            elif self.fault_mode == "noise":
                val += random.uniform(-base, base) # massive jitter
                
        return {
            "sensor_id": sid,
            "raw_value": val,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }

    def run(self):
        if not self.sensors:
            print("No sensors available to simulate.")
            return
            
        print(f"Starting TrustFlood Simulator with {len(self.sensors)} sensors...")
        if self.fault_mode:
            print(f"FAULT INJECTION ACTIVE: {self.fault_mode} on {self.fault_target}")
            
        while True:
            for s in self.sensors:
                reading = self.generate_reading(s)
                try:
                    res = requests.post(f"{API_URL}/sensors/ingest", json=reading)
                    if res.status_code == 200:
                        data = res.json()
                        print(f"[{s['name']}] Raw: {data['raw_value']:.2f} | Trust: {data['final_trust_score']:.0f} | Feature: {data['trust_weighted_feature']:.2f} | {data['validation_status']}")
                except Exception as e:
                    pass # Silently retry on next loop
            
            print("-" * 50)
            time.sleep(3)

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--fault", type=str, choices=["spike", "stuck", "noise"], help="Inject a fault")
    parser.add_argument("--target", type=str, default="res_lvl_1", help="Sensor ID to target")
    parser.add_argument("--setup", action="store_true", help="Reset DB and seed sensors before running")
    args = parser.parse_args()
    
    if args.setup:
        setup_sensors()
        
    sim = Simulator()
    sim.fault_mode = args.fault
    sim.fault_target = args.target
    sim.run()
