"""
ml_inference.py
---------------
Loads the reference Random Forest flood risk model (flood_risk_rf.joblib)
and predicts flood risk for dams using the full 20-feature pipeline.
"""

import os
import json
import logging
import joblib
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, Any, List
from app.config.reservoir_config import DEFAULT_BASIN_FLOOD_FREQUENCY
from app.services.data_connector import compute_upstream_routing, get_season

logger = logging.getLogger(__name__)

MODEL_DIR = os.path.join(os.path.dirname(__file__), "..", "ml_model")

RECOMMENDED_ACTIONS = {
    "Low": [
        "No immediate flood action required",
        "Maintain routine reservoir and river monitoring"
    ],
    "Moderate": [
        "Advise downstream riparian communities to stay alert to local bulletins",
        "District disaster management cell to monitor upstream release trends"
    ],
    "High": [
        "Issue flood advisory to downstream villages and urban areas",
        "Coordinate with WRD and CWC for dam release confirmation",
        "Pre-position emergency response units in vulnerable pockets"
    ],
    "Severe": [
        "Issue immediate evacuation advisory for high-risk downstream zones",
        "Activate district emergency operations center (DEOC)",
        "Establish continuous communication with upstream dam control rooms"
    ]
}

class FloodModel:
    def __init__(self):
        self.model_path = os.path.join(MODEL_DIR, "flood_risk_rf.joblib")
        self.encoder_path = os.path.join(MODEL_DIR, "label_encoder.joblib")
        self.cols_path = os.path.join(MODEL_DIR, "feature_columns.json")
        self.importance_path = os.path.join(MODEL_DIR, "feature_importance.json")

        self.model = None
        self.label_encoder = None
        self.feature_columns = []
        self.feature_importance = {}

        self._load_artifacts()

    def _load_artifacts(self):
        try:
            if os.path.exists(self.model_path):
                self.model = joblib.load(self.model_path)
            if os.path.exists(self.encoder_path):
                self.label_encoder = joblib.load(self.encoder_path)
            if os.path.exists(self.cols_path):
                with open(self.cols_path) as f:
                    self.feature_columns = json.load(f)
            if os.path.exists(self.importance_path):
                with open(self.importance_path) as f:
                    self.feature_importance = json.load(f)
            logger.info("Successfully loaded ML model and feature artifacts.")
        except Exception as e:
            logger.error(f"Failed to load ML artifacts: {e}")

    def predict(self, feature_dict: Dict[str, float]) -> Dict[str, Any]:
        """Legacy helper for demo 6-sensor simulation endpoint."""
        res_lvl = feature_dict.get("res_lvl_1", 15.0)
        dam_flow = feature_dict.get("dam_flow_1", 500.0)
        rain = feature_dict.get("rain_1", 0.0)
        inflow = feature_dict.get("inflow_1", 300.0)
        print(f"\n[DEBUG PREDICT] res_lvl={res_lvl}, dam_flow={dam_flow}, rain={rain}, inflow={inflow}")

        # Basic rule logic for demo simulator
        if res_lvl > 100.0 or (inflow > 1000.0 and rain > 50.0):
            risk_level = "SEVERE"
            conf = 94.5
            exp = "CRITICAL FLOOD RISK: Reservoir level near spillway height combined with extreme inflow."
        elif res_lvl > 50.0 or (inflow > 600.0 and rain > 30.0):
            risk_level = "WARNING"
            conf = 88.0
            exp = "ELEVATED FLOOD RISK: Inflow rates exceeding normal channel capacity."
        elif res_lvl > 20.0 or rain > 20.0:
            risk_level = "WATCH"
            conf = 82.0
            exp = "FLOOD WATCH: Increased precipitation detected in catchment sector."
        else:
            risk_level = "NORMAL"
            conf = 96.0
            exp = "All catchment sensors reporting nominal levels."

        return {
            "risk_level": risk_level,
            "confidence": conf,
            "explanation": exp
        }

    def predict_dam(self, obs: Dict[str, Any]) -> Dict[str, Any]:
        """Runs Random Forest prediction for a dam using the full 20-feature vector."""
        now = datetime.utcnow()
        month = now.month
        season = get_season(month)

        # Apply Trust-weighting to raw observation values if present
        trust_mult = float(obs.get("trust_score", 1.0) or 1.0)
        
        raw_storage_pct = obs.get("storage_percent")
        if raw_storage_pct is None or np.isnan(raw_storage_pct):
            raw_storage_pct = 50.0
        raw_inflow = obs.get("inflow_cumecs")
        if raw_inflow is None or np.isnan(raw_inflow):
            raw_inflow = 0.0
        raw_outflow = obs.get("outflow_cumecs")
        if raw_outflow is None or np.isnan(raw_outflow):
            raw_outflow = 0.0

        # Trust-weighted features
        storage_percent = float(raw_storage_pct)
        inflow_cumecs = float(raw_inflow) * trust_mult
        outflow_cumecs = float(raw_outflow) * trust_mult
        storage_trend = float(obs.get("storage_trend", 0.0) or 0.0)
        rainfall_mm = float(obs.get("rainfall_mm", 0.0) or 0.0)

        # Compute upstream routing parameters
        upstream_info = compute_upstream_routing(obs.get("dam_id", ""), obs)

        # Sine/Cosine month encoding
        month_sin = float(np.sin(2 * np.pi * month / 12.0))
        month_cos = float(np.cos(2 * np.pi * month / 12.0))

        # Construct dataframe row matching feature_columns order exactly
        row_dict = {
            "storage_percent": storage_percent,
            "storage_trend": storage_trend,
            "inflow_cumecs": inflow_cumecs,
            "outflow_cumecs": outflow_cumecs,
            "rainfall_mm": rainfall_mm,
            "basin_flood_frequency_5y": float(DEFAULT_BASIN_FLOOD_FREQUENCY),
            "upstream_release_cumecs": float(upstream_info.get("upstream_release_cumecs") or 0.0),
            "upstream_inflow_cumecs": float(upstream_info.get("upstream_inflow_cumecs") or 0.0),
            "upstream_storage_percent": float(upstream_info.get("upstream_storage_percent") or 0.0),
            "upstream_distance_km": float(upstream_info.get("upstream_distance_km") or 0.0),
            "estimated_velocity_mps": float(upstream_info.get("estimated_velocity_mps") or 0.0),
            "estimated_travel_time_hours": float(upstream_info.get("estimated_travel_time_hours") or 0.0),
            "hours_until_upstream_arrival": float(upstream_info.get("hours_until_upstream_arrival") or 0.0),
            "upstream_pressure_score": float(upstream_info.get("upstream_pressure_score") or 0.0),
            "upstream_dam_count": int(upstream_info.get("upstream_dam_count") or 0),
            "month_sin": month_sin,
            "month_cos": month_cos,
            "season": str(season),
            "river_basin": str(obs.get("river_basin", "Cauvery")),
            "district": str(obs.get("district", "Salem"))
        }

        # Fallback estimation if model files not present
        if not self.model or not self.feature_columns:
            return self._fallback_prediction(obs, row_dict, upstream_info)

        # Convert to pandas DF
        df = pd.DataFrame([row_dict])
        
        try:
            # Ensure correct column ordering matching feature_columns
            df_aligned = df[self.feature_columns]
            
            probs = self.model.predict_proba(df_aligned)[0]
            classes = self.label_encoder.classes_ if self.label_encoder else ["Low", "Moderate", "High", "Severe"]

            prob_dict = {str(cls): float(prob) for cls, prob in zip(classes, probs)}
            predicted_class = str(classes[np.argmax(probs)])
            confidence = float(np.max(probs) * 100.0)

            # Map class names to TrustFlood standardized Risk levels
            risk_map = {"Low": "NORMAL", "Moderate": "WATCH", "High": "WARNING", "Severe": "CRITICAL"}
            risk_level = risk_map.get(predicted_class, "NORMAL")

            explanation = (
                f"{obs.get('name', 'Dam')} is currently at {storage_percent:.1f}% storage with "
                f"inflow of {inflow_cumecs:.0f} m³/s. Upstream release from {upstream_info['upstream_dam_count']} "
                f"dam(s) is {upstream_info['upstream_release_cumecs']:.0f} m³/s (Pressure Score: {upstream_info['upstream_pressure_score']:.1f})."
            )

            return {
                "dam_id": obs.get("dam_id"),
                "dam_name": obs.get("name"),
                "risk_level": risk_level,
                "flood_risk_raw": predicted_class,
                "confidence": round(confidence, 1),
                "probabilities": prob_dict,
                "explanation": explanation,
                "recommended_actions": RECOMMENDED_ACTIONS.get(predicted_class, RECOMMENDED_ACTIONS["Low"]),
                "upstream_info": upstream_info,
                "feature_dict": row_dict
            }
        except Exception as e:
            import traceback
            logger.error(f"Inference error: {e}\n{traceback.format_exc()}")
            return self._fallback_prediction(obs, row_dict, upstream_info)

    def _fallback_prediction(self, obs: Dict[str, Any], row_dict: Dict[str, Any], upstream_info: Dict[str, Any]) -> Dict[str, Any]:
        stg = row_dict["storage_percent"]
        up_rel = row_dict["upstream_release_cumecs"]

        if stg > 85 or up_rel > 500:
            risk_level = "CRITICAL"
            raw_class = "Severe"
            conf = 92.0
        elif stg > 70 or up_rel > 200:
            risk_level = "WARNING"
            raw_class = "High"
            conf = 85.0
        elif stg > 50 or up_rel > 50:
            risk_level = "WATCH"
            raw_class = "Moderate"
            conf = 78.0
        else:
            risk_level = "NORMAL"
            raw_class = "Low"
            conf = 95.0

        return {
            "dam_id": obs.get("dam_id"),
            "dam_name": obs.get("name"),
            "risk_level": risk_level,
            "flood_risk_raw": raw_class,
            "confidence": conf,
            "probabilities": {"Low": 0.7, "Moderate": 0.2, "High": 0.1, "Severe": 0.0},
            "explanation": f"Rule-based safety fallback for {obs.get('name')}: Storage at {stg:.1f}%, Upstream release: {up_rel:.0f} m³/s.",
            "recommended_actions": RECOMMENDED_ACTIONS.get(raw_class, RECOMMENDED_ACTIONS["Low"]),
            "upstream_info": upstream_info,
            "feature_dict": row_dict
        }
