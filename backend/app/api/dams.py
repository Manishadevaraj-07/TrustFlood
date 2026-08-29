from fastapi import APIRouter, Depends, HTTPException
from typing import List, Dict, Any
from datetime import datetime
from app.config.reservoir_config import SUPPORTED_DAMS
from app.services.data_connector import get_all_dam_observations, get_dam_observation, update_all_dam_observations
from app.services.ml_inference import FloodModel

router = APIRouter()
ml_model = FloodModel()

@router.get("/dams")
def list_dams():
    """Returns list of all supported dams and their latest real observations."""
    obs_list = get_all_dam_observations()
    return {"dams": obs_list}

@router.post("/dams/refresh")
def refresh_dams():
    """Triggers an immediate fetch from the AGRISNET reservoir portal."""
    updated = update_all_dam_observations(force_fetch=True)
    return {"status": "ok", "message": "Refreshed AGRISNET data", "count": len(updated)}

@router.get("/dams/{dam_id}")
def get_dam(dam_id: str):
    """Returns observation details for a specific dam."""
    dam_id_upper = dam_id.upper()
    obs = get_dam_observation(dam_id_upper)
    if not obs:
        raise HTTPException(status_code=404, detail=f"Dam '{dam_id}' not found in supported dam network.")
    return obs

@router.get("/dams/{dam_id}/prediction")
def get_dam_prediction(dam_id: str):
    """Runs Random Forest prediction for a specific dam using trust-weighted features and upstream routing."""
    dam_id_upper = dam_id.upper()
    obs = get_dam_observation(dam_id_upper)
    if not obs:
        raise HTTPException(status_code=404, detail=f"Dam '{dam_id}' not found in supported dam network.")

    prediction = ml_model.predict_dam(obs)
    return prediction
