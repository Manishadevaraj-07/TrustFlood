"""
data_connector.py
-----------------
Manages data fetching from AGRISNET, upstream topology resolution, flow routing calculations,
and trust engine feature weighting.
Grounded in open-channel flow hydraulics ported from flowRoutingService.js.
"""

import math
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from app.config.reservoir_config import SUPPORTED_DAMS, AGRISNET_NAME_MAP, DEFAULT_BASIN_FLOOD_FREQUENCY
from app.config.reservoir_network import get_upstream_relationships
from app.services.agrisnet_service import fetch_agrisnet_reservoir_data

logger = logging.getLogger(__name__)

# Cache store in memory for live dam observations
_OBSERVATION_CACHE: Dict[str, Dict[str, Any]] = {}

def get_season(month: int) -> str:
    if month in [12, 1, 2]:
        return "Winter"
    elif month in [3, 4, 5]:
        return "Summer"
    elif month in [6, 7, 8, 9]:
        return "SW_Monsoon"
    else:
        return "NE_Monsoon"

def compute_upstream_routing(dam_id: str, current_obs: Dict[str, Any]) -> Dict[str, Any]:
    """
    Computes full hydrological flow routing, travel times, lead times, and upstream dam contributor status.
    Ported directly from reference flowRoutingService.js.
    """
    relationships = get_upstream_relationships(dam_id)
    if not relationships:
        return {
            "has_upstream": False,
            "upstream_dam_count": 0,
            "total_upstream_release_cumecs": 0.0,
            "avg_upstream_storage_percent": 0.0,
            "max_distance_km": 0.0,
            "estimated_velocity_mps": 0.0,
            "estimated_travel_time_hours": 0.0,
            "hours_until_upstream_arrival": 0.0,
            "estimated_lead_time_hours": 0.0,
            "upstream_pressure_score": 0.0,
            "contributors": [],
            # Legacy keys for ML vector
            "upstream_release_cumecs": 0.0,
            "upstream_inflow_cumecs": 0.0,
            "upstream_storage_percent": 0.0,
            "upstream_distance_km": 0.0,
        }

    contributors = []
    active_releases = []
    max_distance = 0.0
    now = datetime.utcnow()

    for rel in relationships:
        up_id = rel["upstream_id"]
        dist_km = float(rel.get("distance_km", 50.0))
        if dist_km > max_distance:
            max_distance = dist_km

        # Resolve live observation for upstream dam
        up_obs = _OBSERVATION_CACHE.get(up_id)
        
        is_available = (
            up_obs is not None 
            and up_obs.get("data_status") != "UNAVAILABLE"
            and up_obs.get("outflow_cumecs") is not None
        )

        if is_available:
            release = float(up_obs.get("outflow_cumecs") or 0.0)
            inflow = float(up_obs.get("inflow_cumecs") or 0.0) if up_obs.get("inflow_cumecs") is not None else None
            stg_pct = float(up_obs.get("storage_percent") or 0.0) if up_obs.get("storage_percent") is not None else None
            status = up_obs.get("data_status", "FRESH")

            c_obj = {
                "dam_id": up_id,
                "name": rel["upstream"],
                "river": rel.get("river", "River Channel"),
                "relationship_type": rel.get("relationship_type", "direct_upstream"),
                "release_cumecs": release,
                "inflow_cumecs": inflow,
                "storage_percent": stg_pct,
                "distance_km": dist_km,
                "data_status": status,
            }
            contributors.append(c_obj)
            active_releases.append(c_obj)
        else:
            c_obj = {
                "dam_id": up_id,
                "name": rel["upstream"],
                "river": rel.get("river", "River Channel"),
                "relationship_type": rel.get("relationship_type", "direct_upstream"),
                "release_cumecs": None,
                "inflow_cumecs": None,
                "storage_percent": None,
                "distance_km": dist_km,
                "data_status": "UNAVAILABLE",
            }
            contributors.append(c_obj)

    # Combined metrics
    if active_releases:
        total_release = sum(c["release_cumecs"] for c in active_releases if c["release_cumecs"] is not None)
        total_inflow = sum(c["inflow_cumecs"] for c in active_releases if c["inflow_cumecs"] is not None)
        valid_stg = [c["storage_percent"] for c in active_releases if c["storage_percent"] is not None]
        avg_stg = sum(valid_stg) / len(valid_stg) if valid_stg else 0.0

        # Hydraulic open-channel velocity (m/s)
        estimated_velocity = max(1.0, min(4.5, 1.2 + 0.0008 * total_release))
        velocity_kmh = estimated_velocity * 3.6

        # Travel time
        travel_time_hours = max_distance / velocity_kmh if velocity_kmh > 0 else 0.0
        
        # Lead time calculation
        lead_time_hours = travel_time_hours * 0.8
        pressure_score = min(100.0, (total_release / 500.0) * 50.0 + (avg_stg / 100.0) * 50.0)

        # Enrich contributors with travel times
        for c in contributors:
            if c["data_status"] != "UNAVAILABLE":
                c["estimated_velocity_mps"] = round(estimated_velocity, 2)
                c["estimated_travel_time_hours"] = round(c["distance_km"] / velocity_kmh, 1)
            else:
                c["estimated_velocity_mps"] = None
                c["estimated_travel_time_hours"] = None

        return {
            "has_upstream": True,
            "upstream_dam_count": len(relationships),
            "available_source_count": len(active_releases),
            "missing_source_count": len(relationships) - len(active_releases),
            "total_upstream_release_cumecs": round(total_release, 1),
            "avg_upstream_storage_percent": round(avg_stg, 1),
            "max_distance_km": round(max_distance, 1),
            "estimated_velocity_mps": round(estimated_velocity, 2),
            "estimated_travel_time_hours": round(travel_time_hours, 1),
            "hours_until_upstream_arrival": round(travel_time_hours, 1),
            "estimated_lead_time_hours": round(lead_time_hours, 1),
            "upstream_pressure_score": round(pressure_score, 1),
            "contributors": contributors,
            # Legacy ML features
            "upstream_release_cumecs": round(total_release, 1),
            "upstream_inflow_cumecs": round(total_inflow, 1),
            "upstream_storage_percent": round(avg_stg, 1),
            "upstream_distance_km": round(max_distance, 1),
        }
    else:
        # All upstream sources unavailable
        for c in contributors:
            c["estimated_velocity_mps"] = None
            c["estimated_travel_time_hours"] = None

        return {
            "has_upstream": True,
            "upstream_dam_count": len(relationships),
            "available_source_count": 0,
            "missing_source_count": len(relationships),
            "total_upstream_release_cumecs": None,
            "avg_upstream_storage_percent": None,
            "max_distance_km": round(max_distance, 1),
            "estimated_velocity_mps": None,
            "estimated_travel_time_hours": None,
            "hours_until_upstream_arrival": None,
            "estimated_lead_time_hours": None,
            "upstream_pressure_score": 0.0,
            "contributors": contributors,
            # Legacy ML features
            "upstream_release_cumecs": 0.0,
            "upstream_inflow_cumecs": 0.0,
            "upstream_storage_percent": 0.0,
            "upstream_distance_km": round(max_distance, 1),
        }

def update_all_dam_observations(force_fetch: bool = False) -> Dict[str, Any]:
    """Fetches AGRISNET data and updates the memory observation cache for all supported dams."""
    global _OBSERVATION_CACHE
    
    res = fetch_agrisnet_reservoir_data()
    agris_data = res.get("data", {})
    fetch_status = res.get("status", "UNAVAILABLE")
    fetched_at = res.get("fetched_at", datetime.utcnow())

    for dam_id, dam_meta in SUPPORTED_DAMS.items():
        agris_key = dam_meta["agrisnet_name"]
        
        # Match normalized key
        matched_data = agris_data.get(agris_key)
        if not matched_data:
            # Fallback search
            for k, v in agris_data.items():
                if agris_key in k or k in agris_key:
                    matched_data = v
                    break

        prev_obs = _OBSERVATION_CACHE.get(dam_id)
        
        if matched_data:
            # New fresh observation
            curr_stg = matched_data.get("storage_percent")
            prev_stg = prev_obs.get("storage_percent") if prev_obs else None
            trend = (curr_stg - prev_stg) if (curr_stg is not None and prev_stg is not None) else 0.0

            _OBSERVATION_CACHE[dam_id] = {
                "dam_id": dam_id,
                "name": dam_meta["name"],
                "district": dam_meta["district"],
                "river_basin": dam_meta["river_basin"],
                "latitude": dam_meta["latitude"],
                "longitude": dam_meta["longitude"],
                "capacity_mcm": dam_meta["capacity_mcm"],
                "full_depth_ft": dam_meta["full_depth_ft"],
                "storage_mcm": matched_data.get("storage_mcm"),
                "storage_percent": matched_data.get("storage_percent"),
                "storage_trend": round(trend, 2),
                "level_m": matched_data.get("level_m"),
                "inflow_cumecs": matched_data.get("inflow_cumecs"),
                "outflow_cumecs": matched_data.get("outflow_cumecs"),
                "rainfall_mm": 0.0,
                "data_source": dam_meta["data_source"],
                "data_status": "FRESH",
                "fetched_at": fetched_at.isoformat(),
                "trust_score": 0.95,
                "trust_status": "VALID"
            }
        elif prev_obs:
            # Mark cached
            prev_obs["data_status"] = "CACHED"
            _OBSERVATION_CACHE[dam_id] = prev_obs
        else:
            # Data unavailable
            _OBSERVATION_CACHE[dam_id] = {
                "dam_id": dam_id,
                "name": dam_meta["name"],
                "district": dam_meta["district"],
                "river_basin": dam_meta["river_basin"],
                "latitude": dam_meta["latitude"],
                "longitude": dam_meta["longitude"],
                "capacity_mcm": dam_meta["capacity_mcm"],
                "full_depth_ft": dam_meta["full_depth_ft"],
                "storage_mcm": None,
                "storage_percent": None,
                "storage_trend": 0.0,
                "level_m": None,
                "inflow_cumecs": None,
                "outflow_cumecs": None,
                "rainfall_mm": None,
                "data_source": dam_meta["data_source"],
                "data_status": "UNAVAILABLE",
                "fetched_at": fetched_at.isoformat(),
                "trust_score": 0.50,
                "trust_status": "UNAVAILABLE"
            }

    return _OBSERVATION_CACHE

def get_dam_observation(dam_id: str) -> Dict[str, Any]:
    """Returns the observation for a single dam, running update if empty."""
    if not _OBSERVATION_CACHE:
        update_all_dam_observations()
    return _OBSERVATION_CACHE.get(dam_id, {})

def get_all_dam_observations() -> List[Dict[str, Any]]:
    """Returns list of observations for all supported dams."""
    if not _OBSERVATION_CACHE:
        update_all_dam_observations()
    return list(_OBSERVATION_CACHE.values())
