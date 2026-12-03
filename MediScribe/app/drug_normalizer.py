import csv
from pathlib import Path
import requests

DATASET_PATH = Path(__file__).resolve().parent.parent / "data" / "indian_brand_generic.csv"
RXNORM_BASE = "https://rxnav.nlm.nih.gov/REST"

def load_brand_dataset() -> dict:
    mapping = {}
    if not DATASET_PATH.exists():
        return mapping
    with DATASET_PATH.open("r", encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file):
            brand = row.get("brand_name", "").strip().casefold()
            if brand:
                mapping[brand] = {
                    "generic_name": row.get("generic_name", "").strip(),
                    "ingredient": row.get("ingredient", "").strip(),
                    "source": row.get("source", "team-curated; verify before clinical use"),
                }
    return mapping

def normalize_brand(brand_name: str | None, generic_name: str | None, mapping: dict):
    if brand_name:
        found = mapping.get(brand_name.strip().casefold())
        if found:
            return found["generic_name"], "local_verified_dataset"
    return generic_name, "not_mapped"

def lookup_rxnorm(generic_name: str | None):
    if not generic_name:
        return None, "generic_name_missing"
    try:
        response = requests.get(
            f"{RXNORM_BASE}/rxcui.json",
            params={"name": generic_name, "search": 1},
            timeout=8
        )
        response.raise_for_status()
        data = response.json()
        ids = data.get("idGroup", {}).get("rxnormId", [])
        if ids:
            return ids[0], "rxnorm_name_lookup"
        return None, "no_rxnorm_match"
    except requests.RequestException:
        return None, "rxnorm_service_unavailable"
