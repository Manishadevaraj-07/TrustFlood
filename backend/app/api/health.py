"""
health.py
---------
Implements standard API Health Monitoring probes according to the api-health-monitoring skill:
- GET /api/v1/health/live (liveness)
- GET /api/v1/health/ready (readiness)
- GET /api/v1/health/deep (deep health inspection with dependency latencies)
"""

import time
import logging
from datetime import datetime
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.db.database import get_db
from app.services.data_connector import get_all_dam_observations
from app.services.ml_inference import FloodModel

logger = logging.getLogger(__name__)
router = APIRouter()
ml_model = FloodModel()

# Start time tracking for uptime_seconds
_START_TIME = datetime.utcnow()

@router.get("/health/live")
def health_live():
    """Liveness probe - indicates whether the API process is alive."""
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}

@router.get("/health/ready")
def health_ready(db: Session = Depends(get_db)):
    """Readiness probe - indicates whether the API and dependencies can serve traffic."""
    checks = {}
    
    # Check 1: Database
    try:
        db.execute(text("SELECT 1"))
        checks["database"] = "ok"
    except Exception as e:
        logger.error(f"[Health] DB check failed: {e}")
        checks["database"] = "error"

    # Check 2: AGRISNET Data Connector / Scraper state
    dam_obs = get_all_dam_observations()
    fresh_count = sum(1 for d in dam_obs if d.get("data_status") == "FRESH")
    cached_count = sum(1 for d in dam_obs if d.get("data_status") == "CACHED")
    unavailable_count = sum(1 for d in dam_obs if d.get("data_status") == "UNAVAILABLE")

    if fresh_count > 0:
        checks["agrisnet_portal"] = "fresh"
    elif cached_count > 0:
        checks["agrisnet_portal"] = "cached"
    else:
        checks["agrisnet_portal"] = "degraded"

    # Check 3: Random Forest ML Model
    checks["ml_model"] = "ok" if ml_model.model is not None else "degraded"

    # Overall readiness
    is_ready = checks["database"] == "ok"
    
    return {
        "status": "ready" if is_ready else "not_ready",
        "data_freshness": checks["agrisnet_portal"].upper(),
        "checks": checks,
        "monitored_dams_count": len(dam_obs),
        "timestamp": datetime.utcnow().isoformat()
    }

@router.get("/health/deep")
def health_deep(db: Session = Depends(get_db)):
    """Deep health probe - audits latency of dependencies, ML inference time, and dam telemetry freshness."""
    now = datetime.utcnow()
    uptime_seconds = int((now - _START_TIME).total_seconds())

    # Measure DB Latency
    db_start = time.time()
    db_status = "ok"
    try:
        db.execute(text("SELECT 1"))
        db_latency_ms = round((time.time() - db_start) * 1000, 2)
    except Exception as e:
        db_status = "error"
        db_latency_ms = -1.0

    # Measure Dam Observation Fetch / Scraper Latency
    obs_start = time.time()
    dam_obs = get_all_dam_observations()
    obs_latency_ms = round((time.time() - obs_start) * 1000, 2)

    fresh_count = sum(1 for d in dam_obs if d.get("data_status") == "FRESH")
    cached_count = sum(1 for d in dam_obs if d.get("data_status") == "CACHED")
    unavailable_count = sum(1 for d in dam_obs if d.get("data_status") == "UNAVAILABLE")

    # Measure ML Inference Latency on Mettur
    ml_latency_ms = -1.0
    mettur_obs = next((d for d in dam_obs if d.get("dam_id") == "METTUR"), None)
    if mettur_obs:
        ml_start = time.time()
        _ = ml_model.predict_dam(mettur_obs)
        ml_latency_ms = round((time.time() - ml_start) * 1000, 2)

    return {
        "status": "healthy" if db_status == "ok" else "unhealthy",
        "version": "1.0.0",
        "uptime_seconds": uptime_seconds,
        "data_freshness_summary": {
            "total_dams": len(dam_obs),
            "fresh_dams": fresh_count,
            "cached_dams": cached_count,
            "unavailable_dams": unavailable_count,
            "primary_source": "Official Tamil Nadu AGRISNET Portal"
        },
        "dependencies": {
            "sqlite_db": {"status": db_status, "latency_ms": db_latency_ms},
            "agrisnet_scraper": {"status": "ok" if fresh_count > 0 else "cached", "latency_ms": obs_latency_ms},
            "random_forest_ml": {"status": "ok" if ml_model.model is not None else "degraded", "latency_ms": ml_latency_ms}
        },
        "timestamp": now.isoformat()
    }
