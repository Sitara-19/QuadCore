"""End-to-end flow: nurse intake -> doctor prescribes -> guardrail fires -> confirm."""
import os

os.environ["DATABASE_URL"] = "sqlite:///./test_mediscribe.db"
os.environ["SEED_DEMO"] = "1"

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c
    if os.path.exists("test_mediscribe.db"):
        os.remove("test_mediscribe.db")


def login(client, user, pw):
    r = client.post("/auth/login", data={"username": user, "password": pw})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_full_flow(client):
    nurse = login(client, "nurse1", "nurse123")
    doctor = login(client, "doctor1", "doctor123")

    # unauthenticated access is rejected
    assert client.get("/queue").status_code == 401

    # nurse registers a patient with a penicillin allergy
    p = client.post("/patients", headers=nurse, json={
        "name": "Test Patient", "age": 60, "allergies": ["penicillin"], "consent_given": True}).json()

    # a GREEN patient arrives first, then a RED one
    client.post("/visits", headers=nurse, json={
        "patient_id": p["id"], "urgency": "GREEN", "soap": {"chief_complaint": "mild cold"}})
    red = client.post("/visits", headers=nurse, json={
        "patient_id": p["id"], "urgency": "RED",
        "urgency_reasons": ["chest pain", "age 60"],
        "soap": {"chief_complaint": "chest pain, sweating"},
        "medicines": [{"generic_name": "Ecosprin", "dose_mg": 75, "frequency_per_day": 1}]}).json()

    # queue puts RED first
    q = client.get("/queue", headers=doctor).json()
    assert q[0]["urgency"] == "RED" and q[0]["visit_id"] == red["id"]

    # doctor adds warfarin -> severe interaction with aspirin
    alerts = client.post(f"/visits/{red['id']}/medicines", headers=doctor,
                         json=[{"generic_name": "Warfarin"}]).json()
    assert any(a["type"] == "DDI" and a["severity"] == "severe" for a in alerts)

    # a nurse cannot prescribe
    assert client.post(f"/visits/{red['id']}/medicines", headers=nurse,
                       json=[{"generic_name": "Warfarin"}]).status_code == 403

    # brief shows open alerts; acknowledging removes them
    brief = client.get(f"/visits/{red['id']}/brief", headers=doctor).json()
    assert brief["alerts"] and brief["urgency"] == "RED"
    client.post(f"/alerts/{brief['alerts'][0]['id']}/acknowledge", headers=doctor)

    # doctor confirms and finishes the visit
    done = client.post(f"/visits/{red['id']}/confirm", headers=doctor,
                       json={"doctor_notes": "Referred to district hospital"}).json()
    assert done["doctor_confirmed"] and done["status"] == "done"

    # standalone safety check endpoint
    r = client.post("/safety/check", headers=nurse, json={
        "candidates": [{"name": "Amoxicillin"}], "allergies": ["penicillin"]}).json()
    assert r["safe"] is False
