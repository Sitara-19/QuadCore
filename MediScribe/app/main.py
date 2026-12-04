
from pathlib import Path
import uuid
import time
from concurrent.futures import ThreadPoolExecutor

from fastapi import (
    FastAPI,
    File,
    Form,
    UploadFile,
    HTTPException
)

from app.config import MAX_FILE_SIZE_MB
from app.preprocess import (
    analyze_image_quality,
    preprocess_image
)
from app.ocr_engine import extract_ocr_segments
from app.gemini_extract import extract_medicines
from app.drug_normalizer import (
    load_brand_dataset,
    normalize_brand,
    lookup_rxnorm
)

ROOT = Path(__file__).resolve().parent.parent

UPLOAD_DIR = ROOT / "uploads"
PREPROCESS_DIR = ROOT / "preprocessed"

ALLOWED_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp"
}

app = FastAPI(
    title="MediScribe AI - Prescription OCR API",
    description=(
        "Hackathon prototype for prescription digitization. "
        "Image quality checking and enhancement are included. "
        "Clinician verification is mandatory."
    ),
    version="0.2.0"
)


@app.get("/")
def home():
    return {
        "project": "MediScribe AI",
        "module": "Prescription OCR and Drug Normalization",
        "features": [
            "Image quality assessment",
            "Automatic image enhancement",
            "Blur detection",
            "Brightness and contrast checking",
            "Rotation correction",
            "Prescription OCR",
            "Medicine extraction",
            "Drug normalization"
        ],
        "scan_endpoint": "POST /prescription/scan",
        "docs": "/docs"
    }


@app.post("/prescription/scan")
async def scan_prescription(
    file: UploadFile = File(...),
    allow_poor_quality: bool = Form(False)
):

    total_start = time.perf_counter()
    timings = {}

    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=415,
            detail="Upload JPG, PNG or WEBP image only."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=413,
            detail=f"Maximum upload size is {MAX_FILE_SIZE_MB} MB."
        )

    request_id = str(uuid.uuid4())

    suffix = {
        "image/jpeg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp"
    }[file.content_type]

    UPLOAD_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    PREPROCESS_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    original_path = UPLOAD_DIR / f"{request_id}{suffix}"
    processed_path = PREPROCESS_DIR / f"{request_id}.png"

    original_path.write_bytes(content)

    try:
        # Step 1: Assess original image quality.
        stage_start = time.perf_counter()

        image_quality = analyze_image_quality(
            original_path
        )

        timings["image_quality_check_seconds"] = round(
            time.perf_counter() - stage_start,
            3
        )

        quality_status = image_quality["quality_status"]

        # Step 2: Stop extremely unclear images.
        if quality_status == "extremely_unclear":

            raise HTTPException(
                status_code=422,
                detail={
                    "status": "image_rejected",
                    "request_id": request_id,
                    "message": (
                        "This prescription image is extremely unclear. "
                        "Automatic extraction has been stopped."
                    ),
                    "image_quality": image_quality,
                    "action_required": (
                        "Please upload a clearer, well-lit, "
                        "high-resolution prescription image."
                    )
                }
            )

        # Step 3: Very poor images need an explicit user decision.
        if (
            quality_status == "very_poor"
            and not allow_poor_quality
        ):

            return {
                "request_id": request_id,
                "status": "needs_clearer_image",
                "message": (
                    "The uploaded image quality is very poor. "
                    "Please upload a clearer image."
                ),
                "image_quality": image_quality,
                "can_continue": True,
                "continue_instruction": (
                    "If you still want to process this image, "
                    "submit it again with allow_poor_quality=true."
                ),
                "ocr_started": False
            }

        # Step 4: Enhance image before OCR.
        stage_start = time.perf_counter()

        preprocess_image(
            original_path,
            processed_path,
            image_quality
        )

        timings["preprocessing_seconds"] = round(
            time.perf_counter() - stage_start,
            3
        )

        # Step 5: PaddleOCR text extraction.
        stage_start = time.perf_counter()

        ocr_segments = extract_ocr_segments(
            processed_path
        )

        ocr_text = "\n".join(
            item["text"] for item in ocr_segments
        )

        timings["ocr_seconds"] = round(
            time.perf_counter() - stage_start,
            3
        )

        # Step 6: Load Indian brand-to-generic mappings.
        stage_start = time.perf_counter()

        brand_mapping = load_brand_dataset()

        timings["brand_dataset_seconds"] = round(
            time.perf_counter() - stage_start,
            3
        )

        # Step 7: Gemini medicine extraction.
        stage_start = time.perf_counter()

        extraction = extract_medicines(
            processed_path,
            ocr_text,
            brand_mapping
        )

        timings["gemini_seconds"] = round(
            time.perf_counter() - stage_start,
            3
        )

        # Step 8: Prepare medicine normalization.
        rxnorm_start = time.perf_counter()

        medicines = extraction.get("medicines", [])

        prepared_medicines = []

        for medicine in medicines:

            brand = medicine.get("brand_name")
            generic = medicine.get("generic_name")

            mapped_generic, mapping_source = normalize_brand(
                brand,
                generic,
                brand_mapping
            )

            rxnorm_search_name = (
                mapped_generic or generic or brand
            )

            prepared_medicines.append({
                "medicine": medicine,
                "mapped_generic": mapped_generic,
                "mapping_source": mapping_source,
                "rxnorm_search_name": rxnorm_search_name
            })

        # Step 9: Perform RxNorm lookups concurrently.
        search_names = [
            item["rxnorm_search_name"]
            for item in prepared_medicines
        ]

        if search_names:

            max_workers = min(5, len(search_names))

            with ThreadPoolExecutor(
                max_workers=max_workers
            ) as executor:

                rxnorm_results = list(
                    executor.map(
                        lookup_rxnorm,
                        search_names
                    )
                )

        else:
            rxnorm_results = []

        # Step 10: Combine lookup results with medicine data.
        normalized = []

        for item, rxnorm_result in zip(
            prepared_medicines,
            rxnorm_results
        ):

            medicine = item["medicine"]
            mapped_generic = item["mapped_generic"]
            mapping_source = item["mapping_source"]
            rxnorm_search_name = item["rxnorm_search_name"]

            rxnorm_id, rxnorm_lookup_status = rxnorm_result

            brand = medicine.get("brand_name")
            generic = medicine.get("generic_name")

            if (
                rxnorm_id
                and not mapped_generic
                and not generic
                and brand
            ):
                rxnorm_status = (
                    "candidate_requires_clinician_verification"
                )
            else:
                rxnorm_status = rxnorm_lookup_status

            normalized.append({
                **medicine,

                "generic_name": mapped_generic,

                "brand_mapping_source": mapping_source,

                "rxnorm_search_name": rxnorm_search_name,

                "rxnorm_code": rxnorm_id,

                "rxnorm_status": rxnorm_status,

                "rxnorm_lookup_status": rxnorm_lookup_status,

                "needs_human_review": True
            })

        timings["rxnorm_lookup_seconds"] = round(
            time.perf_counter() - rxnorm_start,
            3
        )

        # Step 11: Check OCR confidence.
        low_confidence = any(
            segment["confidence"] is not None
            and segment["confidence"] < 0.80
            for segment in ocr_segments
        )

        # Step 12: Prepare user warnings.
        warnings = list(image_quality["issues"])

        if quality_status == "warning":
            warnings.append(
                "Image enhancement was applied. "
                "Please inspect extracted medicine information."
            )

        if quality_status == "very_poor":
            warnings.append(
                "The user chose to continue despite poor image quality. "
                "Extraction may contain errors."
            )

        if low_confidence:
            warnings.append(
                "One or more OCR text regions have confidence below 0.80."
            )

        if not ocr_segments:
            warnings.append(
                "No OCR text was detected in the uploaded image."
            )

        # Step 13: Calculate total processing time.
        timings["total_processing_seconds"] = round(
            time.perf_counter() - total_start,
            3
        )

        # Step 14: Return structured API response.
        return {
            "request_id": request_id,

            "status": (
                "processed_with_warnings"
                if warnings
                else "processed"
            ),

            "image_quality": image_quality,

            "warnings": warnings,

            "ocr_text": ocr_text,

            "ocr_segments": ocr_segments,

            "medicines": normalized,

            "general_notes": extraction.get(
                "general_notes",
                []
            ),

            "needs_human_review": True,

            "review_reasons": [
                reason
                for reason, condition in [
                    (
                        "All prescription output requires clinician verification.",
                        True
                    ),
                    (
                        "The uploaded image has quality warnings.",
                        quality_status != "good"
                    ),
                    (
                        "One or more OCR text regions have confidence below 0.80.",
                        low_confidence
                    ),
                    (
                        "No OCR text was detected.",
                        len(ocr_segments) == 0
                    )
                ]
                if condition
            ],

            "processing_time": timings
        }

    except HTTPException:
        raise

    except RuntimeError as error:
        raise HTTPException(
            status_code=503,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=(
                f"Prescription processing failed: "
                f"{type(error).__name__}: {error}"
            )
        )

    finally:
        # Remove temporary prescription images.
        original_path.unlink(missing_ok=True)
        processed_path.unlink(missing_ok=True)
