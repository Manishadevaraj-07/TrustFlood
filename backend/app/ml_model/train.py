import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import joblib
import os

MODEL_PATH = os.path.join(os.path.dirname(__file__), "flood_rf_model.pkl")

def generate_synthetic_data(samples=5000):
    """
    Generates synthetic Trust-Weighted feature data for 6 sensors across 4 risk scenarios.
    Note: Since this is POST-trust engine, the features are assumed to already be clamped/smoothed
    by the Trust Engine. So we train on realistic, physically possible data distributions.
    """
    np.random.seed(42)
    
    # Baselines
    # res_lvl: 15.0, flow: 500, rain: 0, inflow: 300, downstream: 2.5, health: 1.0
    
    data = []
    labels = []
    
    for _ in range(samples):
        scenario = np.random.choice(["NORMAL", "WATCH", "WARNING", "SEVERE"], p=[0.6, 0.2, 0.15, 0.05])
        
        # Base values with minor drift
        res_lvl = 15.0 + np.random.normal(0, 0.5)
        flow = 500.0 + np.random.normal(0, 20)
        rain = np.random.exponential(scale=2.0)
        inflow = 300.0 + np.random.normal(0, 30)
        downstream = 2.5 + np.random.normal(0, 0.2)
        health = 1.0
        
        if scenario == "WATCH":
            # Rain picking up, inflow increasing, reservoir rising slightly
            rain = np.random.uniform(10, 30)
            inflow += np.random.uniform(100, 300)
            res_lvl += np.random.uniform(1, 3)
            flow += np.random.uniform(50, 200)
            
        elif scenario == "WARNING":
            # Heavy rain, high inflow, reservoir nearing capacity, downstream rising
            rain = np.random.uniform(30, 80)
            inflow += np.random.uniform(400, 800)
            res_lvl += np.random.uniform(4, 8)
            flow += np.random.uniform(300, 600)
            downstream += np.random.uniform(1, 3)
            
        elif scenario == "SEVERE":
            # Extreme event: massive inflow, reservoir full, max flow, downstream flooding
            rain = np.random.uniform(70, 150)
            inflow += np.random.uniform(1000, 2500)
            res_lvl += np.random.uniform(9, 15) # Assuming > 24m is severe
            flow += np.random.uniform(1000, 3000)
            downstream += np.random.uniform(4, 8)
            
        data.append([res_lvl, flow, rain, inflow, downstream, health])
        labels.append(scenario)
        
    df = pd.DataFrame(data, columns=["res_lvl_1", "dam_flow_1", "rain_1", "inflow_1", "downstream_1", "health_node"])
    return df, np.array(labels)

def train_model():
    print("Generating synthetic data...")
    X, y = generate_synthetic_data()
    
    print("Splitting dataset...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    print("Training Random Forest Classifier...")
    clf = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
    clf.fit(X_train, y_train)
    
    print("Evaluating Model:")
    y_pred = clf.predict(X_test)
    print(classification_report(y_test, y_pred))
    
    print(f"Saving model to {MODEL_PATH}...")
    joblib.dump(clf, MODEL_PATH)
    print("Done.")

if __name__ == "__main__":
    train_model()
