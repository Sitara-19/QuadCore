"""
Drug-Safety Engine: DDI, duplicate therapy, allergy and max-dose checks.
Pure Python (no DB, no network) so it is fast, testable and works offline.
"""
import re
from dataclasses import dataclass
from itertools import combinations

from .safety_data import (
    ALLERGY_CROSS, BRAND_TO_GENERIC, DRUG_CLASSES, DUPLICATE_CLASSES,
    INTERACTION_RULES, MAX_DAILY_MG,
)

SEVERITY_RANK = {"contraindicated": 0, "severe": 1, "moderate": 2, "minor": 3}
_NOISE = re.compile(r"\b(tab|tablet|tablets|cap|capsule|capsules|syp|syrup|inj|injection|\d+\s*mg)\b")


@dataclass
class DrugItem:
    name: str
    dose_mg: float | None = None
    per_day: int | None = None


def normalize(name: str) -> str:
    """'Tab. Ecosprin 75mg' -> 'aspirin'. Unknown names are returned cleaned and lower-case."""
    n = re.sub(r"[^a-z0-9 ]", " ", (name or "").lower())
    n = _NOISE.sub(" ", n)
    n = " ".join(n.split())
    if n in BRAND_TO_GENERIC:
        return BRAND_TO_GENERIC[n]
    for word in n.split():  # e.g. "ecosprin plus" -> first known word
        if word in BRAND_TO_GENERIC:
            return BRAND_TO_GENERIC[word]
    return n


def _tokens(generic: str) -> set[str]:
    return {generic, *DRUG_CLASSES.get(generic, [])}


def _alert(type_, severity, drugs, message, recommendation=""):
    return {"type": type_, "severity": severity, "drugs": drugs,
            "message": message, "recommendation": recommendation}


def check_safety(
    candidates: list[DrugItem],
    current: list[DrugItem] | None = None,
    allergies: list[str] | None = None,
) -> list[dict]:
    """
    candidates : newly added / just-scanned drugs being checked
    current    : drugs the patient is already taking
    allergies  : e.g. ["penicillin", "aspirin"]
    Returns alerts sorted by severity (worst first).
    """
    current = current or []
    allergies = [normalize(a) for a in (allergies or [])]

    items = [(DrugItem(normalize(d.name), d.dose_mg, d.per_day), True) for d in candidates]
    items += [(DrugItem(normalize(d.name), d.dose_mg, d.per_day), False) for d in current]

    alerts: list[dict] = []
    best_pair: dict[frozenset, dict] = {}

    # ---- Drug-drug interactions + duplicates (only pairs that involve a candidate) ----
    for (a, a_new), (b, b_new) in combinations(items, 2):
        if not (a_new or b_new):
            continue
        pair = frozenset((a.name, b.name))

        if a.name == b.name:
            if pair not in best_pair:
                best_pair[pair] = _alert(
                    "DUPLICATE", "moderate", sorted(pair),
                    f"Duplicate therapy: {a.name} appears more than once.",
                    "Confirm the patient should take only one.")
            continue

        ta, tb = _tokens(a.name), _tokens(b.name)
        for x, y, sev, msg, rec in INTERACTION_RULES:
            if (x in ta and y in tb) or (y in ta and x in tb):
                found = _alert("DDI", sev, sorted(pair), msg, rec)
                old = best_pair.get(pair)
                if old is None or SEVERITY_RANK[sev] < SEVERITY_RANK[old["severity"]]:
                    best_pair[pair] = found

        shared = (set(DRUG_CLASSES.get(a.name, [])) & set(DRUG_CLASSES.get(b.name, []))) & DUPLICATE_CLASSES
        if shared and pair not in best_pair:
            best_pair[pair] = _alert(
                "DUPLICATE", "moderate", sorted(pair),
                f"Same-class therapy: {a.name} and {b.name} are both {', '.join(sorted(shared))}.",
                "Avoid taking two drugs of the same class together.")
    alerts.extend(best_pair.values())

    # ---- Allergies ----
    seen = set()
    for drug, _ in items:
        toks = _tokens(drug.name)
        for allergy in allergies:
            if allergy in toks:
                key = ("A", drug.name, allergy)
                if key not in seen:
                    seen.add(key)
                    alerts.append(_alert(
                        "ALLERGY", "contraindicated", [drug.name],
                        f"Patient is allergic to {allergy}; {drug.name} is a {allergy}-related drug.",
                        "Do not give. Choose an alternative."))
            for cross in ALLERGY_CROSS.get(allergy, []):
                if cross in toks:
                    key = ("X", drug.name, allergy)
                    if key not in seen:
                        seen.add(key)
                        alerts.append(_alert(
                            "ALLERGY", "moderate", [drug.name],
                            f"Patient is allergic to {allergy}; {drug.name} ({cross}) has possible cross-reactivity.",
                            "Use with caution or choose an alternative."))

    # ---- Max daily dose ----
    for drug, _ in items:
        limit = MAX_DAILY_MG.get(drug.name)
        if limit and drug.dose_mg and drug.per_day:
            total = drug.dose_mg * drug.per_day
            if total > limit:
                alerts.append(_alert(
                    "DOSE", "severe", [drug.name],
                    f"{drug.name}: {total:g} mg/day exceeds the usual adult maximum of {limit} mg/day.",
                    "Re-check dose, frequency and patient age/weight."))

    alerts.sort(key=lambda a: SEVERITY_RANK[a["severity"]])
    return alerts
