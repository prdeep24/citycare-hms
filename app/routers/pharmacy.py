import datetime as dt

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select

from ..core import get_db, now
from ..deps import current_user, get_or_404, log, require, row
from ..models import Medicine, Patient, Prescription

router = APIRouter(prefix="/api", tags=["pharmacy"])


class MedIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    qty: int = Field(0, ge=0)
    unit: str = "tabs"
    price: float = Field(0, ge=0)
    reorder_level: int = Field(10, ge=0)
    expiry: dt.date | None = None


class StockIn(BaseModel):
    delta: int = Field(ge=-100000, le=100000)


class RxItem(BaseModel):
    drug: str = Field(min_length=2, max_length=100)
    dose: str = Field("As directed", max_length=100)
    qty: int = Field(1, ge=1, le=1000)


class RxIn(BaseModel):
    patient_id: int
    items: list[RxItem] = Field(min_length=1, max_length=20)


def mdict(m: Medicine) -> dict:
    return row(m, low=m.qty <= m.reorder_level, expired=bool(m.expiry and m.expiry < dt.date.today()))


def rdict(r: Prescription) -> dict:
    return row(r, patient_name=r.patient.name, doctor_name=r.doctor.name)


@router.get("/medicines")
def list_meds(_=Depends(current_user), db=Depends(get_db)):
    return [mdict(m) for m in db.scalars(select(Medicine).order_by(Medicine.name))]


@router.post("/medicines", status_code=201)
def add_med(body: MedIn, user=Depends(require("admin", "pharmacist")), db=Depends(get_db)):
    if db.scalar(select(Medicine).where(func.lower(Medicine.name) == body.name.lower())):
        raise HTTPException(409, "Medicine already exists. Add stock instead.")
    m = Medicine(**body.model_dump())
    db.add(m)
    log(db, user, "medicine.add", body.name)
    db.commit()
    return mdict(m)


@router.post("/medicines/{mid}/stock")
def adjust(mid: int, body: StockIn, user=Depends(require("admin", "pharmacist")), db=Depends(get_db)):
    m = get_or_404(db, Medicine, mid, "Medicine")
    if m.qty + body.delta < 0:
        raise HTTPException(400, "Stock cannot go below zero")
    m.qty += body.delta
    log(db, user, "medicine.stock", f"{m.name} {body.delta:+d}")
    db.commit()
    return mdict(m)


@router.delete("/medicines/{mid}", status_code=204)
def delete_med(mid: int, user=Depends(require("admin", "pharmacist")), db=Depends(get_db)):
    m = get_or_404(db, Medicine, mid, "Medicine")
    log(db, user, "medicine.delete", m.name)
    db.delete(m)
    db.commit()


@router.get("/prescriptions")
def list_rx(user=Depends(require("admin", "doctor", "pharmacist")), db=Depends(get_db)):
    stmt = select(Prescription).order_by(Prescription.id.desc())
    if user.role == "doctor":
        stmt = stmt.where(Prescription.doctor_id == user.id)
    return [rdict(r) for r in db.scalars(stmt).unique()]


@router.post("/prescriptions", status_code=201)
def create_rx(body: RxIn, user=Depends(require("doctor")), db=Depends(get_db)):
    get_or_404(db, Patient, body.patient_id, "Patient")
    rx = Prescription(patient_id=body.patient_id, doctor_id=user.id, items=[i.model_dump() for i in body.items])
    db.add(rx)
    db.flush()
    log(db, user, "prescription.create", f"RX-{1000 + rx.id}")
    db.commit()
    return rdict(rx)


@router.post("/prescriptions/{rid}/dispense")
def dispense(rid: int, user=Depends(require("admin", "pharmacist")), db=Depends(get_db)):
    rx = get_or_404(db, Prescription, rid, "Prescription")
    if rx.status != "pending":
        raise HTTPException(409, f"Prescription is already {rx.status}")
    meds = []
    for it in rx.items:
        m = db.scalar(select(Medicine).where(func.lower(Medicine.name) == it["drug"].lower()))
        if not m:
            raise HTTPException(400, f"{it['drug']} is not in the pharmacy stock list")
        if m.qty < it["qty"]:
            raise HTTPException(400, f"Not enough stock for {m.name} (have {m.qty}, need {it['qty']})")
        meds.append((m, it["qty"]))
    for m, q in meds:
        m.qty -= q
    rx.status, rx.dispensed_at = "dispensed", now()
    log(db, user, "prescription.dispense", f"RX-{1000 + rx.id}")
    db.commit()
    return rdict(rx)


@router.post("/prescriptions/{rid}/cancel")
def cancel_rx(rid: int, user=Depends(require("admin", "doctor")), db=Depends(get_db)):
    rx = get_or_404(db, Prescription, rid, "Prescription")
    if user.role == "doctor" and rx.doctor_id != user.id:
        raise HTTPException(403, "This is not your prescription")
    if rx.status != "pending":
        raise HTTPException(409, f"Prescription is already {rx.status}")
    rx.status = "cancelled"
    log(db, user, "prescription.cancel", f"RX-{1000 + rx.id}")
    db.commit()
    return rdict(rx)
