from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from ..audit import audit
from ..database import get_db
from ..models import Alert, Medication, Patient, User, Visit, utcnow
from ..realtime import manager
from ..safety import SEVERITY_RANK, DrugItem, check_safety, normalize
from ..schemas import (AlertOut, MedicineIn, QueueItem, StatusUpdate, VisitConfirm,
                       VisitCreate, VisitOut)
from ..security import get_current_user, require_roles

router = APIRouter(tags=["visits"])
URGENCY_RANK = {"RED": 0, "YELLOW": 1, "GREEN": 2}


def _to_item(m: Medication) -> DrugItem:
    return DrugItem(m.generic_name, m.dose_mg, m.frequency_per_day)


def _add_medicines(db: Session, patient: Patient, visit: Visit, meds: list[MedicineIn]) -> list[Medication]:
    rows = []
    for m in meds:
        generic = normalize(m.generic_name)
        if m.source == "prescription_scan":
            # A fresh scan of the same drug replaces the older copy (avoids false "duplicate" alerts).
            for old in db.scalars(select(Medication).where(
                    Medication.patient_id == patient.id, Medication.generic_name == generic,
                    Medication.active.is_(True))).all():
                old.active = False
        row = Medication(
            patient_id=patient.id, visit_id=visit.id,
            generic_name=generic, brand_name=m.brand_name, rxnorm=m.rxnorm,
            dose_text=m.dose_text, dose_mg=m.dose_mg, frequency_per_day=m.frequency_per_day,
            duration_days=m.duration_days, confidence=m.confidence, source=m.source)
        db.add(row)
        rows.append(row)
    db.flush()
    return rows


def _run_safety(db: Session, patient: Patient, visit: Visit, new_rows: list[Medication]) -> list[Alert]:
    """Check the new drugs against everything the patient already takes + allergies."""
    new_ids = {r.id for r in new_rows}
    existing = db.scalars(select(Medication).where(
        Medication.patient_id == patient.id, Medication.active.is_(True))).all()
    current = [_to_item(m) for m in existing if m.id not in new_ids]
    found = check_safety([_to_item(r) for r in new_rows], current, patient.allergies or [])

    created = []
    for a in found:
        alert = Alert(visit_id=visit.id, patient_id=patient.id, type=a["type"], severity=a["severity"],
                      drugs=a["drugs"], message=a["message"], recommendation=a["recommendation"])
        db.add(alert)
        created.append(alert)
    db.flush()
    return created


def _load_visit(db: Session, visit_id: int) -> Visit:
    visit = db.scalar(select(Visit).where(Visit.id == visit_id).options(
        selectinload(Visit.medications), selectinload(Visit.alerts), selectinload(Visit.patient)))
    if not visit:
        raise HTTPException(404, "Visit not found")
    return visit


@router.post("/visits", response_model=VisitOut, status_code=201)
async def create_visit(body: VisitCreate, db: Session = Depends(get_db),
                       user: User = Depends(require_roles("nurse", "doctor", "admin"))):
    """Called after Part 2 (OCR) and Part 3 (triage) finish. Stores everything + runs the safety check."""
    patient = db.get(Patient, body.patient_id)
    if not patient:
        raise HTTPException(404, "Patient not found")
    visit = Visit(patient_id=patient.id, created_by=user.id, transcript=body.transcript,
                  language=body.language, soap=body.soap, urgency=body.urgency,
                  urgency_reasons=body.urgency_reasons, vitals=body.vitals,
                  prescription_image=body.prescription_image)
    db.add(visit)
    db.flush()
    rows = _add_medicines(db, patient, visit, body.medicines)
    alerts = _run_safety(db, patient, visit, rows) if rows else []
    audit(db, user, "create_visit", "visit", visit.id,
          {"urgency": visit.urgency, "alerts": len(alerts)})
    db.commit()
    await manager.broadcast({"event": "queue_updated", "visit_id": visit.id, "urgency": visit.urgency})
    return _load_visit(db, visit.id)


@router.get("/queue", response_model=list[QueueItem])
def queue(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """Doctor dashboard list: RED first, then YELLOW, then GREEN; longest-waiting first inside a colour."""
    visits = db.scalars(select(Visit).where(Visit.status != "done").options(
        selectinload(Visit.patient), selectinload(Visit.alerts))).all()
    now = utcnow()
    items = []
    for v in visits:
        open_alerts = [a for a in v.alerts if not a.acknowledged]
        worst = min(open_alerts, key=lambda a: SEVERITY_RANK[a.severity]).severity if open_alerts else None
        soap = v.soap or {}
        complaint = soap.get("chief_complaint") or soap.get("subjective") or v.transcript[:120]
        items.append((URGENCY_RANK.get(v.urgency, 3), v.created_at, QueueItem(
            visit_id=v.id, patient_id=v.patient_id, patient_name=v.patient.name, age=v.patient.age,
            urgency=v.urgency, urgency_reasons=v.urgency_reasons or [], chief_complaint=str(complaint),
            status=v.status, waiting_minutes=int((now - v.created_at).total_seconds() // 60),
            open_alerts=len(open_alerts), worst_alert=worst)))
    items.sort(key=lambda t: (t[0], t[1]))
    return [i[2] for i in items]


@router.get("/visits/{visit_id}", response_model=VisitOut)
def get_visit(visit_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    visit = _load_visit(db, visit_id)
    audit(db, user, "view_visit", "visit", visit_id)
    db.commit()
    return visit


@router.get("/visits/{visit_id}/brief")
def doctor_brief(visit_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    """The 1-page summary the doctor reads before the consultation."""
    visit = _load_visit(db, visit_id)
    p = visit.patient
    active_meds = db.scalars(select(Medication).where(
        Medication.patient_id == p.id, Medication.active.is_(True))).all()
    past = db.scalars(select(Visit).where(Visit.patient_id == p.id, Visit.id != visit.id)
                      .order_by(Visit.created_at.desc()).limit(5)).all()
    soap = visit.soap or {}
    audit(db, user, "view_brief", "visit", visit_id)
    db.commit()
    return {
        "visit_id": visit.id,
        "urgency": visit.urgency,
        "urgency_reasons": visit.urgency_reasons,
        "patient": {"id": p.id, "name": p.name, "age": p.age, "sex": p.sex, "language": p.language,
                    "allergies": p.allergies, "chronic_conditions": p.conditions},
        "symptoms": soap.get("subjective") or soap.get("chief_complaint") or visit.transcript,
        "soap": soap,
        "vitals": visit.vitals,
        "current_medicines": [
            {"generic_name": m.generic_name, "brand_name": m.brand_name, "dose": m.dose_text,
             "frequency_per_day": m.frequency_per_day, "low_confidence": (m.confidence or 1) < 0.7}
            for m in active_meds],
        "alerts": [AlertOut.model_validate(a).model_dump()
                   for a in visit.alerts if not a.acknowledged],
        "past_visits": [{"visit_id": v.id, "date": v.created_at.date().isoformat(),
                         "urgency": v.urgency,
                         "summary": (v.soap or {}).get("assessment") or (v.soap or {}).get("subjective") or ""}
                        for v in past],
        "doctor_confirmed": visit.doctor_confirmed,
        "disclaimer": "AI-generated decision support. The doctor must review and confirm.",
    }


@router.post("/visits/{visit_id}/medicines", response_model=list[AlertOut])
async def prescribe_medicines(visit_id: int, meds: list[MedicineIn], db: Session = Depends(get_db),
                              user: User = Depends(require_roles("doctor", "admin"))):
    """Doctor adds a new drug -> instant safety check (the 'guardrail' moment in the demo).
    Alerts WARN; they never block - the doctor decides."""
    visit = _load_visit(db, visit_id)
    for m in meds:
        m.source = "doctor_new"
    rows = _add_medicines(db, visit.patient, visit, meds)
    alerts = _run_safety(db, visit.patient, visit, rows)
    audit(db, user, "prescribe", "visit", visit_id,
          {"drugs": [r.generic_name for r in rows], "alerts": len(alerts)})
    db.commit()
    await manager.broadcast({"event": "queue_updated", "visit_id": visit_id})
    return alerts


@router.post("/alerts/{alert_id}/acknowledge", response_model=AlertOut)
async def acknowledge_alert(alert_id: int, db: Session = Depends(get_db),
                            user: User = Depends(require_roles("doctor", "admin"))):
    alert = db.get(Alert, alert_id)
    if not alert:
        raise HTTPException(404, "Alert not found")
    alert.acknowledged = True
    alert.acknowledged_by = user.id
    alert.acknowledged_at = utcnow()
    audit(db, user, "acknowledge_alert", "alert", alert_id)
    db.commit()
    await manager.broadcast({"event": "queue_updated", "visit_id": alert.visit_id})
    return alert


@router.patch("/visits/{visit_id}/status", response_model=VisitOut)
async def set_status(visit_id: int, body: StatusUpdate, db: Session = Depends(get_db),
                     user: User = Depends(require_roles("doctor", "nurse", "admin"))):
    visit = _load_visit(db, visit_id)
    visit.status = body.status
    audit(db, user, "set_status", "visit", visit_id, {"status": body.status})
    db.commit()
    await manager.broadcast({"event": "queue_updated", "visit_id": visit_id})
    return visit


@router.post("/visits/{visit_id}/confirm", response_model=VisitOut)
async def confirm_visit(visit_id: int, body: VisitConfirm, db: Session = Depends(get_db),
                        user: User = Depends(require_roles("doctor", "admin"))):
    """Human-in-the-loop: the doctor reviews, optionally overrides urgency, and signs off."""
    visit = _load_visit(db, visit_id)
    detail = {}
    if body.urgency_override and body.urgency_override != visit.urgency:
        detail["urgency_changed"] = f"{visit.urgency} -> {body.urgency_override}"
        visit.urgency = body.urgency_override
    visit.doctor_confirmed = True
    visit.doctor_notes = body.doctor_notes
    if body.mark_done:
        visit.status = "done"
    audit(db, user, "confirm_visit", "visit", visit_id, detail)
    db.commit()
    await manager.broadcast({"event": "queue_updated", "visit_id": visit_id})
    return visit
