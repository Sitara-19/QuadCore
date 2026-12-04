
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.models.patient import Patient

router = APIRouter(prefix="/patients", tags=["Patients"])


class PatientCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    age: int = Field(ge=0, le=120)
    gender: str = Field(min_length=1, max_length=30)
    symptoms: str = Field(min_length=2, max_length=2000)
    medical_history: str = Field(default="", max_length=3000)
    allergies: list[str] = Field(default_factory=list)
    current_medications: list[str] = Field(default_factory=list)


@router.post("/", status_code=201)
def register_patient(
    patient: PatientCreate,
    db: Session = Depends(get_db)
):
    new_patient = Patient(**patient.model_dump())

    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)

    return {
        "message": "Patient registered successfully",
        "patient": {
            "patient_id": new_patient.patient_id,
            **patient.model_dump(),
            "created_at": new_patient.created_at.isoformat()
        }
    }


@router.get("/")
def get_patients(db: Session = Depends(get_db)):
    patients = db.query(Patient).all()

    return {
        "total_patients": len(patients),
        "patients": [
            {
                "patient_id": p.patient_id,
                "full_name": p.full_name,
                "age": p.age,
                "gender": p.gender,
                "symptoms": p.symptoms,
                "medical_history": p.medical_history,
                "allergies": p.allergies,
                "current_medications": p.current_medications,
                "created_at": p.created_at.isoformat()
            }
            for p in patients
        ]
    }


@router.get("/{patient_id}")
def get_patient(
    patient_id: str,
    db: Session = Depends(get_db)
):
    patient = db.query(Patient).filter(
        Patient.patient_id == patient_id
    ).first()

    if patient is None:
        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    return {
        "patient_id": patient.patient_id,
        "full_name": patient.full_name,
        "age": patient.age,
        "gender": patient.gender,
        "symptoms": patient.symptoms,
        "medical_history": patient.medical_history,
        "allergies": patient.allergies,
        "current_medications": patient.current_medications,
        "created_at": patient.created_at.isoformat()
    }
