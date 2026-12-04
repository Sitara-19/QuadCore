
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from uuid import uuid4
from backend.app.services.ocr_service import extract_text
from backend.app.services.medicine_extractor import extract_medicine_candidates

router = APIRouter(
    prefix="/prescriptions",
    tags=["Prescriptions"]
)

UPLOAD_DIR = Path("uploads/prescriptions")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

ALLOWED_TYPES = {"image/jpeg", "image/png"}

@router.post("/upload")
async def upload_prescription(
    file: UploadFile = File(...)
):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail="Only JPG and PNG images are allowed"
        )

    contents = await file.read()

    if len(contents) > 5 * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail="File must be smaller than 5 MB"
        )

    filename = f"{uuid4()}{Path(file.filename).suffix.lower()}"
    file_path = UPLOAD_DIR / filename


    file_path.write_bytes(contents)
    ocr_result = extract_text(str(file_path))
    medicine_result = extract_medicine_candidates(ocr_result)

    return {
        "message": "Prescription uploaded and processed successfully",
        "filename": filename,
        "status": "processed",
        "ocr_result": ocr_result,
        "medicine_extraction": medicine_result
    }