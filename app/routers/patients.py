from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import or_, select

from ..core import get_db
from ..deps import current_user, get_or_404, log, require, row
from ..models import Patient, User, Vital

router = APIRouter(prefix="/api/patients", tags=["patients"])
Status = Literal["waiting", "urgent", "ready"]


class PatientIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    age: int | None = Field(None, ge=0, le=130)
    gender: str | None = None
    phone: str | None = None
    doctor_id: int | None = None
    dept: str | None = None
    status: Status = "waiting"


class PatientPatch(BaseModel):
    name: str | None = Field(None, min_length=2, max_length=100)
    age: int | None = Field(None, ge=0, le=130)
    gender: str | None = None
    phone: str | None = None
    doctor_id: int | None = None
    dept: str | None = None
    status: Status | None = None


class VitalIn(BaseModel):
    temp: float | None = Field(None, ge=30, le=45)
    pulse: int | None = Field(None, ge=20, le=250)
    bp: str | None = Field(None, pattern=r"^\d{2,3}/\d{2,3}$")
    spo2: int | None = Field(None, ge=50, le=100)


def pdict(p: Patient) -> dict:
    return row(p, doctor_name=p.doctor.name if p.doctor else None, ward_name=p.ward.name if p.ward else None)


def check_doctor(db, doctor_id):
    if doctor_id is not None:
        d = db.get(User, doctor_id)
        if not d or d.role != "doctor":
            raise HTTPException(400, "Doctor not found")


@router.get("")
def list_patients(q: str = "", status: str = "", mine: bool = False, user=Depends(current_user), db=Depends(get_db)):
    stmt = select(Patient).order_by(Patient.id.desc())
    if q:
        stmt = stmt.where(or_(Patient.name.ilike(f"%{q}%"), Patient.phone.ilike(f"%{q}%")))
    if status:
        stmt = stmt.where(Patient.status == status)
    if mine:
        stmt = stmt.where(Patient.doctor_id == user.id)
    return [pdict(p) for p in db.scalars(stmt).unique()]


@router.post("", status_code=201)
def create_patient(body: PatientIn, user=Depends(require("admin", "receptionist")), db=Depends(get_db)):
    check_doctor(db, body.doctor_id)
    p = Patient(**body.model_dump())
    db.add(p)
    db.flush()
    log(db, user, "patient.create", f"PT-{1000 + p.id} {p.name}")
    db.commit()
    return pdict(p)


@router.patch("/{pid}")
def update_patient(pid: int, body: PatientPatch, user=Depends(require("admin", "receptionist", "nurse", "doctor")), db=Depends(get_db)):
    p = get_or_404(db, Patient, pid, "Patient")
    data = body.model_dump(exclude_unset=True)
    if user.role in ("nurse", "doctor"):
        data = {k: v for k, v in data.items() if k == "status"}
    check_doctor(db, data.get("doctor_id"))
    for k, v in data.items():
        setattr(p, k, v)
    log(db, user, "patient.update", f"PT-{1000 + p.id}")
    db.commit()
    return pdict(p)


@router.delete("/{pid}", status_code=204)
def delete_patient(pid: int, user=Depends(require("admin")), db=Depends(get_db)):
    p = get_or_404(db, Patient, pid, "Patient")
    log(db, user, "patient.delete", f"PT-{1000 + p.id} {p.name}")
    try:
        db.delete(p)
        db.commit()
    except Exception:
        db.rollback()
        raise HTTPException(409, "Patient has appointments, bills or tests and cannot be deleted")


@router.get("/{pid}/vitals")
def vitals(pid: int, _=Depends(current_user), db=Depends(get_db)):
    get_or_404(db, Patient, pid, "Patient")
    rows = db.scalars(select(Vital).where(Vital.patient_id == pid).order_by(Vital.id.desc()).limit(10))
    return [row(v) for v in rows]


@router.post("/{pid}/vitals", status_code=201)
def add_vitals(pid: int, body: VitalIn, user=Depends(require("admin", "nurse", "doctor")), db=Depends(get_db)):
    p = get_or_404(db, Patient, pid, "Patient")
    if not any(v is not None for v in body.model_dump().values()):
        raise HTTPException(400, "Enter at least one reading")
    v = Vital(patient_id=pid, recorded_by=user.name, **body.model_dump())
    parts = [f"{body.temp} C" if body.temp else None, f"{body.pulse} bpm" if body.pulse else None,
             body.bp, f"SpO2 {body.spo2}%" if body.spo2 else None]
    p.vitals = ", ".join(x for x in parts if x)
    db.add(v)
    log(db, user, "vitals.add", f"PT-{1000 + pid}")
    db.commit()
    return row(v)
