from fastapi import APIRouter, Depends

from ..models import User
from ..safety import DrugItem, check_safety
from ..schemas import SafetyAlert, SafetyCheckIn, SafetyCheckOut
from ..security import get_current_user

router = APIRouter(prefix="/safety", tags=["drug-safety"])


@router.post("/check", response_model=SafetyCheckOut)
def safety_check(body: SafetyCheckIn, user: User = Depends(get_current_user)):
    """Stateless check - handy for the frontend ('is this drug safe to add?') and for testing."""
    alerts = check_safety(
        candidates=[DrugItem(d.name, d.dose_mg, d.per_day) for d in body.candidates],
        current=[DrugItem(d.name, d.dose_mg, d.per_day) for d in body.current],
        allergies=body.allergies,
    )
    return SafetyCheckOut(safe=not alerts, alerts=[SafetyAlert(**a) for a in alerts])
