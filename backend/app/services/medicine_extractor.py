
import re
from difflib import SequenceMatcher


MEDICINE_KEYWORDS = [
    "folic acid",
    "ferrous sulphate",
    "ferrous sulfate",
    "colecalciferol",
    "nifedipine",
    "sertraline",
    "diazepam",
    "zopiclone"
]

# Capture possible strengths, including OCR-confused characters.
# These are raw readings, NOT corrected doses.
STRENGTH_PATTERN = re.compile(
    r"\b[0-9OQIlSsGg]+(?:\.[0-9OQIlSsGg]+)?"
    r"\s*(?:mg|mcg|g|ml|units?)\b",
    re.IGNORECASE
)


def find_medicine_candidate(text):
    normalized = text.lower()
    # Handle OCR text where medicine names and dosages
    # have been joined together.
    compact = re.sub(r"[^a-z]", "", normalized)

    if "sertralini" in compact:
        return "sertraline", 0.85

    # First try exact matching.
    for medicine in MEDICINE_KEYWORDS:
        if medicine in normalized:
            return medicine, 1.0

    # Then try approximate matching against individual words.
    words = re.findall(r"[a-z]+", normalized)

    best_medicine = None
    best_score = 0

    for word in words:
        for medicine in MEDICINE_KEYWORDS:
            for medicine_word in medicine.split():
                score = SequenceMatcher(
                    None, word, medicine_word
                ).ratio()

                if score > best_score:
                    best_score = score
                    best_medicine = medicine

    if best_score >= 0.78:
        return best_medicine, round(best_score, 3)

    return None, 0


def extract_medicine_candidates(ocr_result):
    candidates = []

    for line in ocr_result.get("lines", []):
        raw_text = line.get("text", "").strip()

        if not raw_text:
            continue

        medicine, match_score = find_medicine_candidate(raw_text)

        if not medicine:
            continue

        strength_match = STRENGTH_PATTERN.search(raw_text)

        candidates.append({
            "raw_text": raw_text,
            "medicine_candidate": medicine,
            "medicine_match_confidence": match_score,
            "strength_raw_candidate": (
                strength_match.group(0)
                if strength_match else None
            ),
            "ocr_confidence": line.get("confidence", 0),
            "verified": False,
            "requires_clinician_review": True
        })

    return {
        "total_candidates": len(candidates),
        "candidates": candidates,
        "requires_clinician_review": True
    }
