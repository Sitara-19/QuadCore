import csv
import re
from functools import lru_cache
from pathlib import Path

import requests


DATASET_PATH = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "indian_brand_generic.csv"
)

RXNORM_BASE = "https://rxnav.nlm.nih.gov/REST"
REQUEST_TIMEOUT = 8

# Known equivalent generic names used by different naming systems.
NAME_ALIASES = {
    "paracetamol": "acetaminophen",
    "acetaminophen": "acetaminophen",
}


def clean_name(value):
    """Normalize medicine names for comparison."""

    if not value:
        return ""

    value = str(value).strip().casefold()
    value = re.sub(r"\s+", " ", value)

    return value


def comparable_name(value):
    """Convert known equivalent names to a common name."""

    cleaned = clean_name(value)
    return NAME_ALIASES.get(cleaned, cleaned)


def load_brand_dataset() -> dict:
    """Load Indian brand-to-generic mappings from CSV."""

    mapping = {}

    if not DATASET_PATH.exists():
        return mapping

    with DATASET_PATH.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        required_columns = {
            "brand_name",
            "generic_name",
            "ingredient",
            "source"
        }

        if not required_columns.issubset(
            set(reader.fieldnames or [])
        ):
            raise ValueError(
                "Brand dataset is missing required CSV columns."
            )

        for row in reader:

            brand = clean_name(row.get("brand_name"))
            generic = str(
                row.get("generic_name") or ""
            ).strip()

            ingredient = str(
                row.get("ingredient") or ""
            ).strip()

            source = str(
                row.get("source") or ""
            ).strip()

            if not brand or not generic:
                continue

            if brand in mapping:

                existing = mapping[brand]

                if (
                    existing["generic_name"].casefold()
                    != generic.casefold()
                ):
                    mapping[brand] = {
                        "generic_name": "",
                        "ingredient": "",
                        "source": "conflicting_dataset_entries"
                    }

                continue

            mapping[brand] = {
                "generic_name": generic,
                "ingredient": ingredient,
                "source": source
            }

    return mapping


def normalize_brand(
    brand_name: str | None,
    generic_name: str | None,
    mapping: dict
):
    """Match a brand against the local dataset."""

    if brand_name:

        brand_key = clean_name(brand_name)
        found = mapping.get(brand_key)

        if found:

            mapped_generic = found.get("generic_name")

            if mapped_generic:
                return (
                    mapped_generic,
                    "local_dataset_candidate"
                )

            if (
                found.get("source")
                == "conflicting_dataset_entries"
            ):
                return (
                    generic_name,
                    "dataset_conflict"
                )

    return generic_name, "not_mapped"


def verify_rxnorm_name(rxcui: str, search_name: str):
    """
    Verify the returned RxNorm concept name.

    This checks the ingredient name, not the exact
    medicine strength, dosage, or formulation.
    """

    response = requests.get(
        f"{RXNORM_BASE}/rxcui/{rxcui}/properties.json",
        timeout=REQUEST_TIMEOUT
    )

    response.raise_for_status()

    data = response.json()
    properties = data.get("properties")

    if not isinstance(properties, dict):
        return False, "rxnorm_invalid_response"

    returned_name = properties.get("name")

    if not returned_name:
        return False, "rxnorm_invalid_response"

    if comparable_name(returned_name) == comparable_name(search_name):
        return True, "rxnorm_name_verified"

    return False, "rxnorm_name_mismatch"


@lru_cache(maxsize=512)
def lookup_rxnorm(generic_name: str | None):
    """Search RxNorm and verify the returned concept name."""

    search_name = (
        str(generic_name).strip()
        if generic_name
        else ""
    )

    if not search_name:
        return None, "generic_name_missing"

    try:

        response = requests.get(
            f"{RXNORM_BASE}/rxcui.json",
            params={
                "name": search_name,
                "search": 2
            },
            timeout=REQUEST_TIMEOUT
        )

        response.raise_for_status()

        data = response.json()

        id_group = data.get("idGroup", {})
        ids = id_group.get("rxnormId", [])

        if isinstance(ids, str):
            ids = [ids]

        valid_ids = list(dict.fromkeys(
            str(value).strip()
            for value in ids
            if str(value).strip().isdigit()
        ))

        if not valid_ids:
            return None, "no_rxnorm_match"

        verified_ids = []

        for rxcui in valid_ids:

            try:
                is_verified, status = verify_rxnorm_name(
                    rxcui,
                    search_name
                )

                if is_verified:
                    verified_ids.append(rxcui)

            except requests.Timeout:
                return None, "rxnorm_service_unavailable"

            except requests.RequestException:
                return None, "rxnorm_service_unavailable"

            except (ValueError, TypeError, AttributeError):
                return None, "rxnorm_invalid_response"

        if len(verified_ids) == 1:
            return verified_ids[0], "rxnorm_name_verified"

        if len(verified_ids) > 1:
            return None, "multiple_rxnorm_candidates"

        return None, "rxnorm_name_mismatch"

    except requests.Timeout:
        return None, "rxnorm_service_unavailable"

    except requests.RequestException:
        return None, "rxnorm_service_unavailable"

    except (ValueError, TypeError, AttributeError):
        return None, "rxnorm_invalid_response"
