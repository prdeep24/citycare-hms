import datetime as dt

from fastapi import APIRouter, Depends
from sqlalchemy import func, select

from ..core import get_db
from ..deps import current_user, require, row
from ..models import (Appointment, Audit, Invoice, LabTest, Medicine, Patient, Prescription, Task, User)

router = APIRouter(prefix="/api", tags=["dashboard"])


def count(db, model, *conds):
    stmt = select(func.count()).select_from(model)
    if conds:
        stmt = stmt.where(*conds)
    return db.scalar(stmt) or 0


@router.get("/dashboard")
def dashboard(user=Depends(current_user), db=Depends(get_db)):
    today = dt.date.today()
    pending_lab = count(db, LabTest, LabTest.status != "completed")
    low = db.scalars(select(Medicine)).all()
    low_n = sum(1 for m in low if m.qty <= m.reorder_level)
    unpaid = count(db, Invoice, Invoice.status != "paid")
    admitted = count(db, Patient, Patient.ward_id.is_not(None))
    r = user.role
    if r == "admin":
        s = [("Patients", count(db, Patient), "user"), ("Staff", count(db, User, User.active == True), "users"),  # noqa: E712
             ("Appointments today", count(db, Appointment, Appointment.date == today), "cal"), ("Admitted", admitted, "bed"),
             ("Unpaid invoices", unpaid, "file"), ("Low stock", low_n, "pill")]
    elif r == "doctor":
        s = [("My patients", count(db, Patient, Patient.doctor_id == user.id), "user"),
             ("My appointments today", count(db, Appointment, Appointment.doctor_id == user.id, Appointment.date == today), "cal"),
             ("Lab pending", pending_lab, "flask"),
             ("My pending prescriptions", count(db, Prescription, Prescription.doctor_id == user.id, Prescription.status == "pending"), "file")]
    elif r == "receptionist":
        s = [("Patients", count(db, Patient), "user"), ("Appointments today", count(db, Appointment, Appointment.date == today), "cal"),
             ("Waiting", count(db, Patient, Patient.status == "waiting"), "clock"), ("Unpaid invoices", unpaid, "file")]
    elif r == "nurse":
        s = [("My open tasks", count(db, Task, Task.user_id == user.id, Task.done == False), "tasks"),  # noqa: E712
             ("Urgent patients", count(db, Patient, Patient.status == "urgent"), "heart"), ("Admitted", admitted, "bed")]
    elif r == "pharmacist":
        s = [("Medicines", len(low), "pill"), ("Low stock", low_n, "flask"),
             ("To dispense", count(db, Prescription, Prescription.status == "pending"), "file")]
    else:
        s = [("Tests", count(db, LabTest), "flask"), ("Pending", pending_lab, "clock"),
             ("Completed", count(db, LabTest, LabTest.status == "completed"), "check")]
    stmt = select(Audit).order_by(Audit.id.desc()).limit(5)
    if r != "admin":
        stmt = stmt.where(Audit.user_id == user.id)
    return {"stats": s, "recent": [row(a, user=a.user.name if a.user else None) for a in db.scalars(stmt).unique()]}


@router.get("/audit")
def audit(_=Depends(require("admin")), db=Depends(get_db)):
    return [row(a, user=a.user.name if a.user else "system") for a in db.scalars(select(Audit).order_by(Audit.id.desc()).limit(200)).unique()]
