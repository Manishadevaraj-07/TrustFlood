# TrustFlood

TrustFlood is a trust-aware flood early-warning and response system. 

It collects simulated real-time reservoir/dam sensor readings, validates each reading, calculates a deterministic trust score for every sensor, and uses the validated sensor data plus trust information in a flood-risk prediction pipeline.

## Core Mechanism

The system uses a **Trust-Weighted Mean Reversion** formula for ML features:
1. `Trust Score (0-100)` is calculated deterministically using schema bounds, rate of change, cross-sensor agreement, temporal consistency, freshness, and history.
2. `Trust Weight (w)` = `Trust Score / 100` (drops to 0 if score < 20).
3. `Feature Value` = `(w * Raw_Value) + ((1 - w) * Baseline_Value)`

This ensures that broken sensors (low trust) are mathematically damped towards their safe baseline, preventing false positive flood alerts.

## Project Structure
- `backend/`: FastAPI Python server, SQLite DB, ML Pipeline.
- `frontend/`: React Dashboard.
- `simulator/`: Python script to generate sensor telemetry and inject faults.
