from contextlib import asynccontextmanager

import jwt
from fastapi import Depends, FastAPI, Query, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .config import settings
from .database import Base, SessionLocal, engine, get_db
from .models import Alert, AuditLog, Patient, User, Visit
from .realtime import manager
from .routers import auth, patients, safety, visits
from .security import decode_token, hash_password, require_roles


def seed_demo_data() -> None:
    """Creates demo logins + one patient so the team can test immediately."""
    with SessionLocal() as db:
        if db.scalar(select(func.count(User.id))) == 0:
            db.add_all([
                User(username="admin", full_name="Admin", role="admin", hashed_password=hash_password("admin123")),
                User(username="nurse1", full_name="Lakshmi (Nurse)", role="nurse", hashed_password=hash_password("nurse123")),
                User(username="doctor1", full_name="Dr. Rao", role="doctor", hashed_password=hash_password("doctor123")),
            ])
        if db.scalar(select(func.count(Patient.id))) == 0:
            db.add(Patient(name="Ramesh Gowda", age=58, sex="M", phone="9000000001", language="kn",
                           allergies=["penicillin"], conditions=["Type 2 diabetes"], consent_given=True))
        db.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)  # use Alembic migrations for production
    if settings.seed_demo:
        seed_demo_data()
    yield


app = FastAPI(title="MediScribe AI - Backend", version="1.0.0", lifespan=lifespan,
              description="Clinical intake, triage queue and drug-safety engine. Decision support only.")

app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins,
                   allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

app.include_router(auth.router)
app.include_router(patients.router)
app.include_router(visits.router)
app.include_router(safety.router)


@app.get("/health", tags=["meta"])
def health():
    return {"status": "ok"}


@app.get("/analytics/summary", tags=["analytics"])
def analytics(db: Session = Depends(get_db), user: User = Depends(require_roles("doctor", "admin"))):
    """Numbers for the PHC impact dashboard (great for the pitch)."""
    total = db.scalar(select(func.count(Visit.id))) or 0
    by_urgency = dict(db.execute(select(Visit.urgency, func.count(Visit.id)).group_by(Visit.urgency)).all())
    alerts_by_type = dict(db.execute(select(Alert.type, func.count(Alert.id)).group_by(Alert.type)).all())
    severe = db.scalar(select(func.count(Alert.id)).where(
        Alert.severity.in_(["severe", "contraindicated"]))) or 0
    return {"total_visits": total, "by_urgency": by_urgency,
            "alerts_by_type": alerts_by_type, "severe_alerts_caught": severe}


@app.get("/audit", tags=["analytics"])
def audit_log(limit: int = 100, db: Session = Depends(get_db),
              user: User = Depends(require_roles("admin"))):
    rows = db.scalars(select(AuditLog).order_by(AuditLog.id.desc()).limit(min(limit, 500))).all()
    return [{"time": r.timestamp, "user": r.username, "action": r.action,
             "entity": r.entity, "entity_id": r.entity_id, "detail": r.detail} for r in rows]


@app.websocket("/ws/queue")
async def ws_queue(ws: WebSocket, token: str = Query(...)):
    """Connect with ws://host:8000/ws/queue?token=<JWT>. Receives {"event":"queue_updated"} pushes."""
    try:
        decode_token(token)
    except jwt.PyJWTError:
        await ws.close(code=1008)
        return
    await manager.connect(ws)
    try:
        while True:
            await ws.receive_text()  # keep-alive; client may send "ping"
    except WebSocketDisconnect:
        manager.disconnect(ws)
