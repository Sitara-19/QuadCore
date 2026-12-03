
from fastapi import FastAPI
from backend.app.routes.patients import router as patient_router
from backend.app.database import engine, Base
from backend.app.models.patient import Patient
from backend.app.routes.prescriptions import router as prescription_router

Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="MediScribe AI",
    description="Intelligent Clinical Triage and Prescription Assistant",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to MediScribe AI!",
        "status": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "MediScribe AI"
    }


# Connect patient APIs
app.include_router(patient_router)
app.include_router(prescription_router)