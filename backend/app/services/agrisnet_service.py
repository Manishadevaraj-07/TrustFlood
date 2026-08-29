"""
agrisnet_service.py
-------------------
Python BeautifulSoup scraper for the Tamil Nadu AGRISNET reservoir portal:
https://tnagriculture.in/ARS/home/reservoir

Parses columns dynamically using header matching.
Unit conversions:
- Mcft -> MCM (* 0.0283168466)
- Cusecs -> Cumecs (* 0.0283168466)
- Ft -> M (* 0.3048)
"""

import logging
import re
import requests
from bs4 import BeautifulSoup
from typing import Dict, Any, Optional, List
from datetime import datetime

logger = logging.getLogger(__name__)

AGRISNET_URL = "https://tnagriculture.in/ARS/home/reservoir"
DEFAULT_TIMEOUT = 15

HEADER_PATTERNS = {
    "reservoir_name": [r"reservoir", r"reservoirs", r"dam\s*name"],
    "full_depth_ft": [r"full.*depth"],
    "full_capacity_mcft": [r"full.*capacity"],
    "current_level_ft": [r"current.*level"],
    "current_storage_mcft": [r"current.*storage"],
    "current_inflow_cusecs": [r"inflow"],
    "current_outflow_cusecs": [r"discharge", r"outflow"],
}

CUSEC_TO_CUMEC = 0.0283168466
MCFT_TO_MCM = 0.0283168466
FT_TO_M = 0.3048

def parse_numeric(raw: Any) -> Optional[float]:
    if raw is None:
        return None
    s = str(raw).replace(",", "").strip()
    cleaned = re.sub(r"[^\d.\-]", "", s)
    if not cleaned or cleaned in ["-", "."]:
        return None
    try:
        val = float(cleaned)
        return val
    except ValueError:
        return None

def fetch_agrisnet_reservoir_data() -> Dict[str, Any]:
    """
    Fetches and parses the official AGRISNET reservoir table.
    Returns:
        {
            "status": "FRESH" | "UNAVAILABLE",
            "fetched_at": datetime,
            "data": { normalized_agrisnet_name: { fields... } }
        }
    """
    headers = {
        "User-Agent": "TNFloodWatch-TrustFlood/1.0 (+academic-research-project)"
    }
    
    try:
        response = requests.get(AGRISNET_URL, headers=headers, timeout=DEFAULT_TIMEOUT)
        response.raise_for_status()
    except Exception as e:
        logger.warning(f"[AGRISNET Scraper] Failed to fetch {AGRISNET_URL}: {e}")
        return {
            "status": "UNAVAILABLE",
            "fetched_at": datetime.utcnow(),
            "data": {},
            "error": str(e)
        }

    soup = BeautifulSoup(response.text, "html.parser")
    tables = soup.find_all("table")
    if not tables:
        return {
            "status": "UNAVAILABLE",
            "fetched_at": datetime.utcnow(),
            "data": {},
            "error": "No tables found on page"
        }

    # Find reservoir table
    target_table = None
    column_mapping = {}

    for table in tables:
        rows = table.find_all("tr")
        if not rows:
            continue
        
        # Check header rows
        for row in rows[:3]:
            headers_cells = row.find_all(["th", "td"])
            header_texts = [cell.get_text(strip=True) for cell in headers_cells]
            
            mapping = {}
            for idx, text in enumerate(header_texts):
                for field, patterns in HEADER_PATTERNS.items():
                    for pat in patterns:
                        if re.search(pat, text, re.IGNORECASE):
                            mapping[field] = idx
                            break
            
            if "reservoir_name" in mapping and len(mapping) >= 3:
                target_table = table
                column_mapping = mapping
                break
        if target_table:
            break

    if not target_table or "reservoir_name" not in column_mapping:
        # Fallback: simple positional assumption if dynamic matching fails
        target_table = tables[0]
        column_mapping = {
            "reservoir_name": 1 if len(target_table.find_all("tr")[0].find_all(["th", "td"])) > 1 else 0,
            "full_depth_ft": 2,
            "full_capacity_mcft": 3,
            "current_level_ft": 4,
            "current_storage_mcft": 5,
            "current_inflow_cusecs": 6,
            "current_outflow_cusecs": 7,
        }

    parsed_data = {}
    rows = target_table.find_all("tr")

    for row in rows:
        cells = row.find_all(["td", "th"])
        if len(cells) <= max(column_mapping.values(), default=0):
            continue

        raw_name = cells[column_mapping["reservoir_name"]].get_text(strip=True)
        if not raw_name or "reservoir" in raw_name.lower() or "sl.no" in raw_name.lower():
            continue

        norm_name = re.sub(r"[^A-Z0-9]", "", raw_name.upper())

        def get_val(key):
            if key in column_mapping and column_mapping[key] < len(cells):
                return parse_numeric(cells[column_mapping[key]].get_text(strip=True))
            return None

        full_depth_ft = get_val("full_depth_ft")
        full_cap_mcft = get_val("full_capacity_mcft")
        curr_level_ft = get_val("current_level_ft")
        curr_storage_mcft = get_val("current_storage_mcft")
        curr_inflow_cusecs = get_val("current_inflow_cusecs")
        curr_outflow_cusecs = get_val("current_outflow_cusecs")

        # Convert units
        capacity_mcm = full_cap_mcft * MCFT_TO_MCM if full_cap_mcft is not None else None
        storage_mcm = curr_storage_mcft * MCFT_TO_MCM if curr_storage_mcft is not None else None
        
        storage_percent = None
        if capacity_mcm and capacity_mcm > 0 and storage_mcm is not None:
            storage_percent = round((storage_mcm / capacity_mcm) * 100.0, 2)

        inflow_cumecs = curr_inflow_cusecs * CUSEC_TO_CUMEC if curr_inflow_cusecs is not None else None
        outflow_cumecs = curr_outflow_cusecs * CUSEC_TO_CUMEC if curr_outflow_cusecs is not None else None
        level_m = curr_level_ft * FT_TO_M if curr_level_ft is not None else None

        parsed_data[norm_name] = {
            "raw_name": raw_name,
            "full_depth_ft": full_depth_ft,
            "full_capacity_mcft": full_cap_mcft,
            "current_level_ft": curr_level_ft,
            "current_storage_mcft": curr_storage_mcft,
            "current_inflow_cusecs": curr_inflow_cusecs,
            "current_outflow_cusecs": curr_outflow_cusecs,
            "capacity_mcm": round(capacity_mcm, 2) if capacity_mcm is not None else None,
            "storage_mcm": round(storage_mcm, 2) if storage_mcm is not None else None,
            "storage_percent": storage_percent,
            "level_m": round(level_m, 2) if level_m is not None else None,
            "inflow_cumecs": round(inflow_cumecs, 2) if inflow_cumecs is not None else None,
            "outflow_cumecs": round(outflow_cumecs, 2) if outflow_cumecs is not None else None,
        }

    return {
        "status": "FRESH" if parsed_data else "UNAVAILABLE",
        "fetched_at": datetime.utcnow(),
        "data": parsed_data
    }
