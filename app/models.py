from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


def utcnow() -> datetime:
    """Naive UTC time (works the same on SQLite and PostgreSQL)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    full_name: Mapped[str] = mapped_column(String(100), default="")
    hashed_password: Mapped[str] = mapped_column(String(300))
    role: Mapped[str] = mapped_column(String(20))  # nurse | doctor | admin


class Patient(Base):
    __tablename__ = "patients"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(120), index=True)
    age: Mapped[int] = mapped_column(Integer)
    sex: Mapped[str] = mapped_column(String(10), default="")
    phone: Mapped[str] = mapped_column(String(20), default="")
    abha_id: Mapped[str] = mapped_column(String(30), default="")  # ABDM Health ID (Phase 3)
    language: Mapped[str] = mapped_column(String(20), default="en")
    allergies: Mapped[list] = mapped_column(JSON, default=list)
    conditions: Mapped[list] = mapped_column(JSON, default=list)  # chronic conditions
    consent_given: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    visits: Mapped[list["Visit"]] = relationship(back_populates="patient", order_by="Visit.created_at.desc()")
    medications: Mapped[list["Medication"]] = relationship(back_populates="patient")


class Visit(Base):
    __tablename__ = "visits"
    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"), index=True)
    created_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)

    status: Mapped[str] = mapped_column(String(20), default="waiting")  # waiting|in_consultation|done
    urgency: Mapped[str] = mapped_column(String(10), default="GREEN")   # RED|YELLOW|GREEN
    urgency_reasons: Mapped[list] = mapped_column(JSON, default=list)
    language: Mapped[str] = mapped_column(String(20), default="en")
    transcript: Mapped[str] = mapped_column(Text, default="")
    soap: Mapped[dict] = mapped_column(JSON, default=dict)    # from Part 3
    vitals: Mapped[dict] = mapped_column(JSON, default=dict)  # bp, spo2, temp, pulse...
    prescription_image: Mapped[str] = mapped_column(String(300), default="")

    doctor_confirmed: Mapped[bool] = mapped_column(Boolean, default=False)
    doctor_notes: Mapped[str] = mapped_column(Text, default="")

    patient: Mapped[Patient] = relationship(back_populates="visits")
    medications: Mapped[list["Medication"]] = relationship(back_populates="visit")
    alerts: Mapped[list["Alert"]] = relationship(back_populates="visit", order_by="Alert.id")


class Medication(Base):
    __tablename__ = "medications"
    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"), index=True)
    visit_id: Mapped[int] = mapped_column(ForeignKey("visits.id"), index=True)
    generic_name: Mapped[str] = mapped_column(String(120), index=True)
    brand_name: Mapped[str] = mapped_column(String(120), default="")
    rxnorm: Mapped[str] = mapped_column(String(30), default="")
    dose_text: Mapped[str] = mapped_column(String(60), default="")
    dose_mg: Mapped[float | None] = mapped_column(Float, nullable=True)
    frequency_per_day: Mapped[int | None] = mapped_column(Integer, nullable=True)
    duration_days: Mapped[int | None] = mapped_column(Integer, nullable=True)
    confidence: Mapped[float | None] = mapped_column(Float, nullable=True)  # OCR confidence 0-1
    source: Mapped[str] = mapped_column(String(20), default="prescription_scan")  # or doctor_new
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    patient: Mapped[Patient] = relationship(back_populates="medications")
    visit: Mapped[Visit] = relationship(back_populates="medications")


class Alert(Base):
    __tablename__ = "alerts"
    id: Mapped[int] = mapped_column(primary_key=True)
    visit_id: Mapped[int] = mapped_column(ForeignKey("visits.id"), index=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patients.id"), index=True)
    type: Mapped[str] = mapped_column(String(20))       # DDI | DUPLICATE | ALLERGY | DOSE
    severity: Mapped[str] = mapped_column(String(20))   # contraindicated|severe|moderate|minor
    drugs: Mapped[list] = mapped_column(JSON, default=list)
    message: Mapped[str] = mapped_column(Text)
    recommendation: Mapped[str] = mapped_column(Text, default="")
    acknowledged: Mapped[bool] = mapped_column(Boolean, default=False)
    acknowledged_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=utcnow)

    visit: Mapped[Visit] = relationship(back_populates="alerts")


class AuditLog(Base):
    """Who did what, and when. Supports DPDP-style accountability."""
    __tablename__ = "audit_log"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    username: Mapped[str] = mapped_column(String(50), default="")
    action: Mapped[str] = mapped_column(String(60))
    entity: Mapped[str] = mapped_column(String(40), default="")
    entity_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    detail: Mapped[dict] = mapped_column(JSON, default=dict)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=utcnow, index=True)
