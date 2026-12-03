# MediScribe AI: Backend (Part 4)

FastAPI + SQLAlchemy + PostgreSQL/SQLite. Holds the data, the doctor queue, and the **drug-safety engine**.
Decision support only: the doctor confirms everything.

## Run

```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                                   # SQLite by default, zero setup
uvicorn app.main:app --reload
```
Open **http://localhost:8000/docs** for interactive API docs (click *Authorize* and log in).

With PostgreSQL + pgvector: `docker compose up --build`

Demo logins (auto-created): `nurse1/nurse123` ┬╖ `doctor1/doctor123` ┬╖ `admin/admin123`

Tests: `pytest -q`

## Endpoints

| Method | Path | Who | Purpose |
|---|---|---|---|
| POST | `/auth/login` | all | Get JWT (form fields `username`, `password`) |
| POST | `/patients` | nurse+ | Register patient (allergies, conditions, consent) |
| GET | `/patients?q=` | all | Search by name / phone / ABHA ID |
| GET | `/patients/{id}/history` | all | Past visits |
| **POST** | **`/visits`** | nurse+ | **Store Part 2 + Part 3 output, auto-run safety check** |
| GET | `/queue` | all | Doctor queue: RED, then YELLOW, then GREEN; longest wait first |
| GET | `/visits/{id}/brief` | all | The 1-page doctor brief |
| POST | `/visits/{id}/medicines` | doctor | Add a new drug and get an instant safety check |
| POST | `/alerts/{id}/acknowledge` | doctor | Doctor reviewed an alert |
| POST | `/visits/{id}/confirm` | doctor | Human-in-the-loop sign-off (can override urgency) |
| POST | `/safety/check` | all | Stateless drug check |
| GET | `/analytics/summary` | doctor | Impact numbers for the pitch |
| GET | `/audit` | admin | Audit log |
| WS | `/ws/queue?token=JWT` | all | Pushes `{"event":"queue_updated"}` |

## JSON contract for the other parts

**Part 2 (OCR) -> `medicines[]`**
```json
{"generic_name":"aspirin","brand_name":"Ecosprin","rxnorm":"1191","dose_text":"75 mg",
 "dose_mg":75,"frequency_per_day":1,"duration_days":30,"confidence":0.82}
```
**Part 3 (Triage) -> `POST /visits`**
```json
{"patient_id":1,"language":"kn","transcript":"...","urgency":"RED",
 "urgency_reasons":["chest pain","left arm pain","age 58"],
 "soap":{"subjective":"...","objective":"...","assessment":"...","plan":"...","chief_complaint":"..."},
 "vitals":{"bp":"150/95","spo2":93,"pulse":110,"temp_c":37.2},
 "medicines":[ ...Part 2 output... ]}
```

## Drug-safety engine (`app/safety.py`)
Checks, in this order of severity: **allergy**, **drug-drug interaction**, **duplicate therapy**, **max daily dose**.
It is pure Python and runs offline. The rules live in `app/safety_data.py`, which is a small demo dataset;
extend it from OpenFDA / DrugBank / CDSCO. Note: NLM's RxNav interaction API was retired in 2024,
so keep the local rules as the main source and use RxNorm only for name -> code mapping.

## Next steps (stretch)
- Alembic migrations instead of `create_all`
- pgvector: add `embedding = mapped_column(Vector(768))` on `Visit` (pip `pgvector`) for "similar past cases" search
- FHIR export: map `Patient`, `Visit`, `Medication` to FHIR `Patient`, `Encounter`, `MedicationRequest`
- Move the secret key and passwords to real secrets before any deployment

---

## Frontend – React + Vite

The frontend is maintained in the root project directory.

- Framework: React
- Build tool: Vite
- Source code: `src/`
- Dependencies and scripts: `package.json`

