import json
import mimetypes
import time
from pathlib import Path

from google import genai
from google.genai import types

from app.config import GEMINI_API_KEY, GEMINI_MODEL


MAX_RETRIES = 3
RETRY_DELAY_SECONDS = 2

EXTRACTION_PROMPT = '''
You are a careful prescription-transcription assistant
supporting a licensed clinician.

Read the prescription image and OCR text.
Extract only information supported by the image, OCR text,
or supplied brand-to-generic mapping data.

Never diagnose, recommend treatment, or invent missing values.

MEDICINE NAME RULES:
1. Preserve the exact medicine name written.
2. Put generic medicine names in generic_name.
3. Put brand names in brand_name.
4. Use a generic name for a brand only when the supplied
   mapping data contains a matching entry.
5. Never guess a generic name.
6. If the medicine name is unclear, return null for both
   name fields and add medicine_name to uncertain_fields.

OTHER RULES:
- Do not infer duration from frequency.
- Distinguish strength from dosage.
- Extract frequency and route only when supported.
- Preserve written directions in raw_directions.
- Missing or unreadable fields must be null.
- Record every missing field in uncertain_fields.

Return ONLY valid JSON in this structure:

{
  "medicines": [
    {
      "brand_name": null,
      "generic_name": null,
      "strength": null,
      "dosage": null,
      "frequency": null,
      "duration": null,
      "route": null,
      "raw_directions": null,
      "uncertain_fields": []
    }
  ],
  "general_notes": [],
  "needs_human_review": true
}

OCR TEXT:
{ocr_text}

BRAND-TO-GENERIC MAPPING DATA:
{brand_mapping}
'''


def validate_medicine_fields(medicines: list) -> list:
    required_fields = [
        "strength", "dosage", "frequency",
        "duration", "route", "raw_directions"
    ]

    expected_fields = [
        "brand_name", "generic_name", "strength",
        "dosage", "frequency", "duration",
        "route", "raw_directions"
    ]

    validated_medicines = []

    for medicine in medicines:
        if not isinstance(medicine, dict):
            continue

        for field in expected_fields:
            medicine.setdefault(field, None)

        uncertain_fields = medicine.get("uncertain_fields", [])
        if not isinstance(uncertain_fields, list):
            uncertain_fields = []

        uncertain_fields = list(dict.fromkeys(
            str(field) for field in uncertain_fields
        ))

        if not medicine.get("brand_name") and not medicine.get("generic_name"):
            uncertain_fields.append("medicine_name")

        for field in required_fields:
            value = medicine.get(field)
            if value is None or (
                isinstance(value, str) and not value.strip()
            ):
                uncertain_fields.append(field)

        medicine["uncertain_fields"] = list(
            dict.fromkeys(uncertain_fields)
        )
        medicine["needs_human_review"] = True
        validated_medicines.append(medicine)

    return validated_medicines


def is_temporary_gemini_error(error: Exception) -> bool:
    message = str(error).upper()
    return (
        "503" in message
        or "UNAVAILABLE" in message
        or "429" in message
        or "RESOURCE_EXHAUSTED" in message
    )


def generate_with_retry(client, prompt, image_bytes, mime_type):
    last_error = None

    for attempt in range(MAX_RETRIES):
        try:
            return client.models.generate_content(
                model=GEMINI_MODEL,
                contents=[
                    prompt,
                    types.Part.from_bytes(
                        data=image_bytes,
                        mime_type=mime_type
                    )
                ],
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )

        except Exception as error:
            last_error = error

            if not is_temporary_gemini_error(error):
                raise

            if attempt == MAX_RETRIES - 1:
                break

            delay = RETRY_DELAY_SECONDS * (2 ** attempt)
            print(
                f"Gemini temporarily unavailable. "
                f"Retrying in {delay} seconds "
                f"(attempt {attempt + 2}/{MAX_RETRIES})."
            )
            time.sleep(delay)

    raise RuntimeError(
        f"Gemini service unavailable after {MAX_RETRIES} attempts: "
        f"{last_error}"
    ) from last_error


def extract_medicines(
    image_path: Path,
    ocr_text: str,
    brand_mapping: dict
) -> dict:

    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Check your .env file."
        )

    if not image_path.exists():
        raise FileNotFoundError(
            f"Prescription image not found: {image_path}"
        )

    mime_type, _ = mimetypes.guess_type(str(image_path))

    if mime_type not in ["image/png", "image/jpeg", "image/webp"]:
        raise ValueError(f"Unsupported image format: {mime_type}")

    image_bytes = image_path.read_bytes()

    prompt = EXTRACTION_PROMPT.replace(
        "{ocr_text}",
        ocr_text or "(No OCR text detected)"
    ).replace(
        "{brand_mapping}",
        json.dumps(brand_mapping, ensure_ascii=False)
    )

    client = genai.Client(api_key=GEMINI_API_KEY)

    response = generate_with_retry(
        client, prompt, image_bytes, mime_type
    )

    response_text = response.text or ""
    if not response_text.strip():
        raise ValueError("Gemini returned an empty response.")

    try:
        data = json.loads(response_text)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"Gemini returned invalid JSON: {error}"
        ) from error

    if (
        not isinstance(data, dict)
        or not isinstance(data.get("medicines"), list)
    ):
        raise ValueError(
            "Gemini returned an unexpected JSON structure."
        )

    data["medicines"] = validate_medicine_fields(
        data["medicines"]
    )

    if not isinstance(data.get("general_notes"), list):
        data["general_notes"] = []

    data["needs_human_review"] = True
    return data
