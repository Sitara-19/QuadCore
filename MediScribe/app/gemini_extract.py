
import json
from pathlib import Path

from google import genai
from google.genai import types

from app.config import GEMINI_API_KEY, GEMINI_MODEL


EXTRACTION_PROMPT = '''
You are a careful prescription-transcription assistant supporting a licensed clinician.

Read the prescription image and the OCR text.
Extract only information visibly supported by the image or OCR.

Do not diagnose, recommend treatment, invent missing values,
or guess unclear medicine names, strengths, doses, frequency, or duration.

If a field is unreadable or absent, return null and add it to "uncertain_fields".

Keep the original medicine spelling in brand_name.
Do not convert a brand to a generic unless the mapping is independently verified.

Do not infer duration from frequency.
Distinguish strength (e.g. 500 mg) from dosage (e.g. 1 tablet).
Keep the exact written directions in raw_directions.

Return ONLY valid JSON with this structure:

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

VERIFIED BRAND-TO-GENERIC MAPPING DATA:
{brand_mapping}
'''


def extract_medicines(
    image_path: Path,
    ocr_text: str,
    brand_mapping: dict
) -> dict:

    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Add it to your .env file."
        )

    client = genai.Client(api_key=GEMINI_API_KEY)

    image_bytes = image_path.read_bytes()

    prompt = EXTRACTION_PROMPT.replace(
        "{ocr_text}",
        ocr_text or "(No OCR text detected)"
    ).replace(
        "{brand_mapping}",
        json.dumps(brand_mapping, ensure_ascii=False)
    )

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=[
            prompt,
            types.Part.from_bytes(
                data=image_bytes,
                mime_type="image/png"
            )
        ],
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )
    )

    response_text = response.text or ""
    data = json.loads(response_text)

    if (
        not isinstance(data, dict)
        or not isinstance(data.get("medicines", []), list)
    ):
        raise ValueError(
            "Gemini returned an unexpected JSON structure."
        )

    return data
