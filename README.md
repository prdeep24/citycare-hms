# CityCare HMS API

A backend-first hospital management system. The REST API (FastAPI, SQLAlchemy, JWT) does all the work: authentication, role-based access control, scheduling, billing, pharmacy stock and lab workflows. A small web UI is included only as a demo client.

- Live demo: https://projects-hms.pardeeplabs.com
- Interactive API docs: https://projects-hms.pardeeplabs.com/docs

## What the backend does

- **Auth:** JWT login, account lockout after 5 failed attempts, change password, and a forgot-password flow with a 6 digit code that expires in 10 minutes and allows 5 tries. Codes are emailed over SMTP, or returned in the response in demo mode.
- **Role-based access control:** 6 roles (admin, doctor, receptionist, nurse, pharmacist, lab technician), enforced on the server for every endpoint.
- **Patients and vitals:** CRUD, search, doctor assignment, vitals history.
- **Appointments:** double-booking protection per doctor, date and time; status workflow.
- **Wards and beds:** admit and discharge with capacity checks.
- **Billing:** multi-item invoices, payment methods, CSV export.
- **Pharmacy:** stock with low-stock and expiry flags. Dispensing a prescription checks stock and deducts it in one transaction.
- **Lab:** test orders and results.
- **Operations:** per-role dashboard endpoint, audit log of every write, staff management.

## Tech stack

Python, FastAPI, SQLAlchemy 2, Pydantic v2, PyJWT, SQLite (default) or PostgreSQL, pytest, Docker.

## Project structure

```
app/
  core.py         config, database engine, password hashing, JWT
  models.py       SQLAlchemy tables
  deps.py         auth dependency and require(*roles) permission guard
  routers/        one module per domain: auth, users, patients, appointments,
                  wards, billing, pharmacy, lab, tasks, misc (dashboard, audit)
  seed.py         first admin and demo data
  mail.py         SMTP sender (logs when SMTP is not configured)
tests/            API tests
static/           demo web client (plain HTML and JS, calls the API)
```

## Who can do what

| Area | Read | Write |
|---|---|---|
| Patients | all staff | admin, receptionist (create, edit); doctor, nurse (status only); admin (delete) |
| Vitals | all staff | admin, doctor, nurse |
| Appointments | admin, receptionist, nurse; doctor sees only own | admin, receptionist (book, delete); doctor (own status) |
| Wards | all staff | admin (create); admin, nurse (admit, discharge) |
| Invoices | admin, receptionist | admin, receptionist; admin (delete) |
| Medicines | all staff | admin, pharmacist |
| Prescriptions | admin, pharmacist; doctor sees own | doctor (create); admin, pharmacist (dispense) |
| Lab | admin, doctor, lab, nurse | admin, doctor, lab (order); admin, lab (results) |
| Users and audit log | admin | admin |

## API overview

All routes are under `/api`.

| Group | Endpoints |
|---|---|
| Auth | `POST /auth/login`, `GET /auth/me`, `POST /auth/forgot`, `POST /auth/reset`, `POST /auth/change-password` |
| Users | `GET/POST /users`, `PATCH /users/{id}`, `GET /doctors` |
| Patients | `GET/POST /patients`, `PATCH/DELETE /patients/{id}`, `GET/POST /patients/{id}/vitals` |
| Appointments | `GET/POST /appointments`, `PATCH /appointments/{id}/status`, `DELETE /appointments/{id}` |
| Wards | `GET/POST /wards`, `POST /wards/{id}/admit`, `POST /wards/discharge/{patient_id}` |
| Billing | `GET/POST /invoices`, `POST /invoices/{id}/pay`, `GET /invoices/export.csv` |
| Pharmacy | `GET/POST /medicines`, `POST /medicines/{id}/stock`, `GET/POST /prescriptions`, `POST /prescriptions/{id}/dispense` |
| Lab | `GET/POST /lab`, `PATCH /lab/{id}` |
| Other | `GET /dashboard`, `GET /audit`, `GET /tasks`, `GET /health` |

## Run locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs. With `DEMO_MODE=true` (default) sample data is created. Demo logins: `admin / admin123`, `drchen / doctor123`, `sara / reception123`, `nina / nurse123`, `omar / pharma123`, `ravi / lab12345`.

## Tests

```bash
python -m pytest -q
```

10 tests cover login and lockout rules, the full reset-password flow, role enforcement, appointment conflicts, ward capacity, stock deduction on dispense, invoicing with CSV export, and dashboards.

## Configuration

Copy `.env.example` to `.env`. Main settings: `SECRET_KEY`, `DATABASE_URL`, `DEMO_MODE`, `ADMIN_PASSWORD`, `TOKEN_HOURS`, and optional `SMTP_*` values. With `DEMO_MODE=false` only the admin account is created.

## Deploy

A `Dockerfile` and a `docker-compose.yml` (app plus PostgreSQL) are included. The live demo runs as a systemd service behind nginx on SQLite.
