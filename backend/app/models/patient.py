from sqlalchemy import Column, String, Integer, Text, DateTime
from sqlalchemy.dialects.postgresql import ARRAY
from datetime import datetime, timezone
from backend.app.database import Base
import uuid


class Patient(Base):
    __tablename__ = "patients"

    patient_id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    full_name = Column(String(100), nullable=False)
    age = Column(Integer, nullable=False)
    gender = Column(String(30), nullable=False)
    symptoms = Column(Text, nullable=False)
    medical_history = Column(Text, default="")
    allergies = Column(ARRAY(String), default=list)
    current_medications = Column(ARRAY(String), default=list)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
