from pathlib import Path
import uuid
from fastapi import FastAPI, File, UploadFile, HTTPException
from app.config import MAX_FILE_SIZE_MB
from app.preprocess import preprocess_image
from app.ocr_engine import extract_ocr_segments
from app.gemini_extract import extract_medicines
from app.drug_normalizer import load_brand_dataset, normalize_brand, lookup_rxnorm

ROOT = Path(__file__).resolve().parent.parent
UPLOAD_DIR = ROOT / "uploads"
PREPROCESS_DIR = ROOT / "preprocessed"
ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}

app = FastAPI(
    title="MediScribe AI - Prescription OCR API",
    description="Hackathon prototype for prescription digitization. Clinician verification is mandatory.",
    version="0.1.0"
)

@app.get("/")
def home():
    return {
        "project": "MediScribe AI",
        "module": "Prescription OCR and Drug Normalization",
        "scan_endpoint": "POST /prescription/scan",
        "docs": "/docs"
    }

@app.post("/prescription/scan")
async def scan_prescription(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail="Upload JPG, PNG or WEBP image only.")

    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"Maximum upload size is {MAX_FILE_SIZE_MB} MB.")

    request_id = str(uuid.uuid4())
    suffix = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}[file.content_type]
    UPLOAD_DIR.mkdir(exist_ok=True)
    PREPROCESS_DIR.mkdir(exist_ok=True)
    original_path = UPLOAD_DIR / f"{request_id}{suffix}"
    processed_path = PREPROCESS_DIR / f"{request_id}.png"
    original_path.write_bytes(content)

    try:
        preprocess_image(original_path, processed_path)
        ocr_segments = extract_ocr_segments(processed_path)
        ocr_text = "\n".join(item["text"] for item in ocr_segments)

        brand_mapping = load_brand_dataset()
        extraction = extract_medicines(processed_path, ocr_text, brand_mapping)

        normalized = []
        for medicine in extraction.get("medicines", []):
            brand = medicine.get("brand_name")
            generic = medicine.get("generic_name")
            mapped_generic, mapping_source = normalize_brand(brand, generic, brand_mapping)
            rxnorm_id, rxnorm_status = lookup_rxnorm(mapped_generic)

            normalized.append({
                **medicine,
                "generic_name": mapped_generic,
                "brand_mapping_source": mapping_source,
                "rxnorm_code": rxnorm_id,
                "rxnorm_status": rxnorm_status,
                "needs_human_review": True
            })

        low_confidence = any(
            segment["confidence"] is not None and segment["confidence"] < 0.80
            for segment in ocr_segments
        )
        return {
            "request_id": request_id,
            "status": "processed",
            "ocr_text": ocr_text,
            "ocr_segments": ocr_segments,
            "medicines": normalized,
            "general_notes": extraction.get("general_notes", []),
            "needs_human_review": True,
            "review_reasons": [
                reason for reason, condition in [
                    ("All prescription output requires clinician verification.", True),
                    ("One or more OCR text regions have confidence below 0.80.", low_confidence),
                    ("No OCR text was detected.", len(ocr_segments) == 0)
                ] if condition
            ]
        }
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error))
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"Prescription processing failed: {type(error).__name__}: {error}")
    finally:
        # Keep no uploaded patient image on disk after processing.
        original_path.unlink(missing_ok=True)
        processed_path.unlink(missing_ok=True)
