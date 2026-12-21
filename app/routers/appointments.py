import datetime as dt
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select

from ..core import get_db
from ..deps import current_user, get_or_404, log, require, row
from ..models import Appointment, Patient, User

router = APIRouter(prefix="/api/appointments", tags=["appointments"])
Status = Literal["pending", "confirmed", "checked in", "completed", "cancelled"]


class ApptIn(BaseModel):
    patient_id: int
    doctor_id: int
    date: dt.date
    time: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    dept: str | None = None


class StatusIn(BaseModel):
    status: Status


def adict(a: Appointment) -> dict:
    return row(a, patient_name=a.patient.name, doctor_name=a.doctor.name)


@router.get("")
def list_appts(date: dt.date | None = None, user=Depends(current_user), db=Depends(get_db)):
    stmt = select(Appointment).order_by(Appointment.date, Appointment.time)
    if user.role == "doctor":
        stmt = stmt.where(Appointment.doctor_id == user.id)
    if date:
        stmt = stmt.where(Appointment.date == date)
    return [adict(a) for a in db.scalars(stmt).unique()]


@router.post("", status_code=201)
def book(body: ApptIn, user=Depends(require("admin", "receptionist")), db=Depends(get_db)):
    get_or_404(db, Patient, body.patient_id, "Patient")
    doc = db.get(User, body.doctor_id)
    if not doc or doc.role != "doctor":
        raise HTTPException(400, "Doctor not found")
    clash = db.scalar(select(Appointment).where(
        Appointment.doctor_id == body.doctor_id, Appointment.date == body.date,
        Appointment.time == body.time, Appointment.status != "cancelled"))
    if clash:
        raise HTTPException(409, f"{doc.name} already has an appointment at {body.time} on that day")
    a = Appointment(**body.model_dump(), status="pending")
    a.dept = a.dept or doc.specialty
    db.add(a)
    db.flush()
    log(db, user, "appointment.book", f"{body.date} {body.time} with {doc.name}")
    db.commit()
    return adict(a)


@router.patch("/{aid}/status")
def set_status(aid: int, body: StatusIn, user=Depends(require("admin", "receptionist", "doctor", "nurse")), db=Depends(get_db)):
    a = get_or_404(db, Appointment, aid, "Appointment")
    if user.role == "doctor" and a.doctor_id != user.id:
        raise HTTPException(403, "This is not your appointment")
    a.status = body.status
    log(db, user, "appointment.status", f"#{aid} {body.status}")
    db.commit()
    return adict(a)


@router.delete("/{aid}", status_code=204)
def delete_appt(aid: int, user=Depends(require("admin", "receptionist")), db=Depends(get_db)):
    a = get_or_404(db, Appointment, aid, "Appointment")
    log(db, user, "appointment.delete", f"#{aid}")
    db.delete(a)
    db.commit()
