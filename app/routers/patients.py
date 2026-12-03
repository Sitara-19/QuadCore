from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..audit import audit
from ..database import get_db
from ..models import Patient, User, Visit
from ..schemas import PatientCreate, PatientOut, PatientUpdate, VisitOut
from ..security import get_current_user, require_roles

router = APIRouter(prefix="/patients", tags=["patients"])


@router.post("", response_model=PatientOut, status_code=201)
def create_patient(body: PatientCreate, db: Session = Depends(get_db),
                   user: User = Depends(require_roles("nurse", "doctor", "admin"))):
    patient = Patient(**body.model_dump())
    db.add(patient)
    db.flush()
    audit(db, user, "create_patient", "patient", patient.id)
    db.commit()
    return patient


@router.get("", response_model=list[PatientOut])
def search_patients(q: str = "", limit: int = 50, db: Session = Depends(get_db),
                    user: User = Depends(get_current_user)):
    stmt = select(Patient).order_by(Patient.created_at.desc()).limit(min(limit, 200))
    if q:
        stmt = stmt.where(Patient.name.ilike(f"%{q}%") | Patient.phone.contains(q) | Patient.abha_id.contains(q))
    return db.scalars(stmt).all()


@router.get("/{patient_id}", response_model=PatientOut)
def get_patient(patient_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(404, "Patient not found")
    audit(db, user, "view_patient", "patient", patient_id)
    db.commit()
    return patient


@router.patch("/{patient_id}", response_model=PatientOut)
def update_patient(patient_id: int, body: PatientUpdate, db: Session = Depends(get_db),
                   user: User = Depends(require_roles("nurse", "doctor", "admin"))):
    patient = db.get(Patient, patient_id)
    if not patient:
        raise HTTPException(404, "Patient not found")
    for field, value in body.model_dump(exclude_unset=True).items():
        setattr(patient, field, value)  # assigns a new list, so JSON change is detected
    audit(db, user, "update_patient", "patient", patient_id, body.model_dump(exclude_unset=True))
    db.commit()
    return patient


@router.get("/{patient_id}/history", response_model=list[VisitOut])
def patient_history(patient_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not db.get(Patient, patient_id):
        raise HTTPException(404, "Patient not found")
    visits = db.scalars(select(Visit).where(Visit.patient_id == patient_id)
                        .order_by(Visit.created_at.desc())).all()
    return visits
