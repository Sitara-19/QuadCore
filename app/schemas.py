from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Urgency = Literal["RED", "YELLOW", "GREEN"]
Role = Literal["nurse", "doctor", "admin"]


class ORM(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# ---------- Auth ----------
class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    password: str = Field(min_length=6)
    full_name: str = ""
    role: Role = "nurse"


class UserOut(ORM):
    id: int
    username: str
    full_name: str
    role: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


# ---------- Patients ----------
class PatientCreate(BaseModel):
    name: str
    age: int = Field(ge=0, le=120)
    sex: str = ""
    phone: str = ""
    abha_id: str = ""
    language: str = "en"
    allergies: list[str] = []
    conditions: list[str] = []
    consent_given: bool = False


class PatientUpdate(BaseModel):
    allergies: list[str] | None = None
    conditions: list[str] | None = None
    phone: str | None = None
    language: str | None = None


class PatientOut(ORM):
    id: int
    name: str
    age: int
    sex: str
    phone: str
    abha_id: str
    language: str
    allergies: list[str]
    conditions: list[str]
    consent_given: bool
    created_at: datetime


# ---------- Medicines (shape produced by Part 2 - OCR) ----------
class MedicineIn(BaseModel):
    generic_name: str
    brand_name: str = ""
    rxnorm: str = ""
    dose_text: str = ""
    dose_mg: float | None = None
    frequency_per_day: int | None = None
    duration_days: int | None = None
    confidence: float | None = Field(default=None, ge=0, le=1)
    source: Literal["prescription_scan", "doctor_new"] = "prescription_scan"


class MedicineOut(ORM):
    id: int
    generic_name: str
    brand_name: str
    rxnorm: str
    dose_text: str
    dose_mg: float | None
    frequency_per_day: int | None
    duration_days: int | None
    confidence: float | None
    source: str
    active: bool


# ---------- Alerts ----------
class AlertOut(ORM):
    id: int
    type: str
    severity: str
    drugs: list[str]
    message: str
    recommendation: str
    acknowledged: bool


# ---------- Visits (shape produced by Part 3 - triage) ----------
class VisitCreate(BaseModel):
    patient_id: int
    transcript: str = ""
    language: str = "en"
    soap: dict = {}
    urgency: Urgency = "GREEN"
    urgency_reasons: list[str] = []
    vitals: dict = {}
    medicines: list[MedicineIn] = []
    prescription_image: str = ""


class VisitOut(ORM):
    id: int
    patient_id: int
    created_at: datetime
    status: str
    urgency: str
    urgency_reasons: list[str]
    language: str
    transcript: str
    soap: dict
    vitals: dict
    doctor_confirmed: bool
    doctor_notes: str
    medications: list[MedicineOut] = []
    alerts: list[AlertOut] = []


class VisitConfirm(BaseModel):
    doctor_notes: str = ""
    urgency_override: Urgency | None = None
    mark_done: bool = True


class StatusUpdate(BaseModel):
    status: Literal["waiting", "in_consultation", "done"]


class QueueItem(BaseModel):
    visit_id: int
    patient_id: int
    patient_name: str
    age: int
    urgency: str
    urgency_reasons: list[str]
    chief_complaint: str
    status: str
    waiting_minutes: int
    open_alerts: int
    worst_alert: str | None


# ---------- Standalone safety check ----------
class DrugIn(BaseModel):
    name: str
    dose_mg: float | None = None
    per_day: int | None = None


class SafetyCheckIn(BaseModel):
    candidates: list[DrugIn]
    current: list[DrugIn] = []
    allergies: list[str] = []


class SafetyAlert(BaseModel):
    type: str
    severity: str
    drugs: list[str]
    message: str
    recommendation: str


class SafetyCheckOut(BaseModel):
    safe: bool
    alerts: list[SafetyAlert]
