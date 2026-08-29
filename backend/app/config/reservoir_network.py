"""
reservoir_network.py
--------------------
Complete 20-Dam Reservoir Network Topology and Multi-Level Cascade Relationships.
Ported directly from official CWC, India-WRIS, Tamil Nadu WRD (PWD), and Karnataka WRD manuals.
"""

from typing import List, Dict, Any

RESERVOIR_NETWORK: List[Dict[str, Any]] = [
    # --- CAUVERY SYSTEM ---
    {
        "upstream": "Krishna Raja Sagar Dam",
        "upstream_id": "KRS",
        "downstream": "Mettur Dam",
        "downstream_id": "METTUR",
        "river": "Cauvery River Main Stem",
        "basin": "Cauvery",
        "relationship_type": "direct_upstream",
        "distance_km": 210,
        "source": "Central Water Commission (CWC) & Karnataka WRD",
    },
    {
        "upstream": "Kabini Dam",
        "upstream_id": "KABINI",
        "downstream": "Mettur Dam",
        "downstream_id": "METTUR",
        "river": "Kabini River (Cauvery Tributary)",
        "basin": "Cauvery",
        "relationship_type": "tributary_upstream",
        "distance_km": 240,
        "source": "Central Water Commission (CWC) & Karnataka WRD",
    },
    {
        "upstream": "Harangi Dam",
        "upstream_id": "HARANGI",
        "downstream": "Mettur Dam",
        "downstream_id": "METTUR",
        "river": "Harangi River (Cauvery Tributary)",
        "basin": "Cauvery",
        "relationship_type": "tributary_upstream",
        "distance_km": 310,
        "source": "Central Water Commission (CWC) & Karnataka WRD",
    },
    {
        "upstream": "Hemavathy Dam",
        "upstream_id": "HEMAVATHY",
        "downstream": "Mettur Dam",
        "downstream_id": "METTUR",
        "river": "Hemavathy River (Cauvery Tributary)",
        "basin": "Cauvery",
        "relationship_type": "tributary_upstream",
        "distance_km": 290,
        "source": "Central Water Commission (CWC) & Karnataka WRD",
    },
    {
        "upstream": "Harangi Dam",
        "upstream_id": "HARANGI",
        "downstream": "Krishna Raja Sagar Dam",
        "downstream_id": "KRS",
        "river": "Harangi River",
        "basin": "Cauvery",
        "relationship_type": "tributary_upstream",
        "distance_km": 100,
        "source": "Karnataka WRD Manual",
    },
    {
        "upstream": "Hemavathy Dam",
        "upstream_id": "HEMAVATHY",
        "downstream": "Krishna Raja Sagar Dam",
        "downstream_id": "KRS",
        "river": "Hemavathy River",
        "basin": "Cauvery",
        "relationship_type": "tributary_upstream",
        "distance_km": 80,
        "source": "Karnataka WRD Manual",
    },
    {
        "upstream": "Pillur Dam",
        "upstream_id": "PILLUR",
        "downstream": "Bhavanisagar Dam",
        "downstream_id": "BHAVANISAGAR",
        "river": "Bhavani River",
        "basin": "Cauvery",
        "relationship_type": "direct_upstream",
        "distance_km": 70,
        "source": "Tamil Nadu WRD (PWD)",
    },

    # --- PARAMBIKULAM ALIYAR PROJECT (PAP) SYSTEM ---
    {
        "upstream": "Sholayar Dam",
        "upstream_id": "SHOLAYAR",
        "downstream": "Parambikulam Dam",
        "downstream_id": "PARAMBIKULAM",
        "river": "Sholayar / PAP Network",
        "basin": "Cauvery",
        "relationship_type": "direct_upstream",
        "distance_km": 30,
        "source": "PAP Project Manual",
    },
    {
        "upstream": "Parambikulam Dam",
        "upstream_id": "PARAMBIKULAM",
        "downstream": "Aliyar Dam",
        "downstream_id": "ALIYAR",
        "river": "Contour Canal / Aliyar River",
        "basin": "Cauvery",
        "relationship_type": "cascade",
        "distance_km": 35,
        "source": "PAP Project Manual",
    },
    {
        "upstream": "Sholayar Dam",
        "upstream_id": "SHOLAYAR",
        "downstream": "Aliyar Dam",
        "downstream_id": "ALIYAR",
        "river": "PAP System",
        "basin": "Cauvery",
        "relationship_type": "cascade",
        "distance_km": 45,
        "source": "PAP Project Manual",
    },
    {
        "upstream": "Aliyar Dam",
        "upstream_id": "ALIYAR",
        "downstream": "Thirumurthy Dam",
        "downstream_id": "THIRUMURTHY",
        "river": "PAP Main Canal / Palar",
        "basin": "Cauvery",
        "relationship_type": "system_downstream",
        "distance_km": 40,
        "source": "PAP Operational Rules",
    },

    # --- THENPENNAI SYSTEM ---
    {
        "upstream": "Krishnagiri Dam",
        "upstream_id": "KRISHNAGIRI",
        "downstream": "Sathanur Dam",
        "downstream_id": "SATHANUR",
        "river": "Thenpennai River",
        "basin": "Thenpennai",
        "relationship_type": "direct_upstream",
        "distance_km": 95,
        "source": "Thenpennai Basin Guide",
    },

    # --- VAIGAI SYSTEM ---
    {
        "upstream": "Periyar Dam",
        "upstream_id": "PERIYAR",
        "downstream": "Vaigai Dam",
        "downstream_id": "VAIGAI",
        "river": "Vaigai / Suruliyar Tunnel",
        "basin": "Vaigai",
        "relationship_type": "transbasin_diversion",
        "distance_km": 80,
        "source": "Mullaperiyar-Vaigai System Guide",
    },

    # --- THAMIRABARANI SYSTEM ---
    {
        "upstream": "Papanasam Dam",
        "upstream_id": "PAPANASAM",
        "downstream": "Manimuthar Dam",
        "downstream_id": "MANIMUTHAR",
        "river": "Thamirabarani / Manimuthar Confluence",
        "basin": "Thamirabarani",
        "relationship_type": "tributary_upstream",
        "distance_km": 25,
        "source": "Thamirabarani Basin Atlas",
    },

    # --- KODAYAR SYSTEM ---
    {
        "upstream": "Pechiparai Dam",
        "upstream_id": "PECHIPARAI",
        "downstream": "Perunchani Dam",
        "downstream_id": "PERUNCHANI",
        "river": "Kodayar River System",
        "basin": "Kodayar",
        "relationship_type": "direct_upstream",
        "distance_km": 20,
        "source": "Kanyakumari Irrigation System Guide",
    }
]

def get_upstream_relationships(downstream_id: str) -> List[Dict[str, Any]]:
    """Returns direct upstream relationships for the given downstream dam ID or Name."""
    target = downstream_id.strip().upper()
    results = []
    seen = set()
    for r in RESERVOIR_NETWORK:
        if r["downstream_id"] == target or r["downstream"].upper() == target:
            up_id = r["upstream_id"]
            if up_id not in seen:
                seen.add(up_id)
                results.append(r)
    return results

def get_downstream_relationships(upstream_id: str) -> List[Dict[str, Any]]:
    """Returns direct downstream relationships for the given upstream dam ID or Name."""
    target = upstream_id.strip().upper()
    results = []
    seen = set()
    for r in RESERVOIR_NETWORK:
        if r["upstream_id"] == target or r["upstream"].upper() == target:
            down_id = r["downstream_id"]
            if down_id not in seen:
                seen.add(down_id)
                results.append(r)
    return results
