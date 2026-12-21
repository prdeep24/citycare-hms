from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import func, select

from ..core import get_db
from ..deps import current_user, get_or_404, log, require, row
from ..models import Patient, Ward

router = APIRouter(prefix="/api/wards", tags=["wards"])


class WardIn(BaseModel):
    name: str = Field(min_length=2, max_length=60)
    capacity: int = Field(ge=1, le=500)


class AdmitIn(BaseModel):
    patient_id: int


@router.get("")
def list_wards(_=Depends(current_user), db=Depends(get_db)):
    counts = dict(db.execute(select(Patient.ward_id, func.count()).where(Patient.ward_id.is_not(None)).group_by(Patient.ward_id)).all())
    return [row(w, used=counts.get(w.id, 0)) for w in db.scalars(select(Ward).order_by(Ward.id))]


@router.post("", status_code=201)
def create_ward(body: WardIn, user=Depends(require("admin")), db=Depends(get_db)):
    if db.scalar(select(Ward).where(Ward.name == body.name)):
        raise HTTPException(409, "Ward name already exists")
    w = Ward(**body.model_dump())
    db.add(w)
    log(db, user, "ward.create", body.name)
    db.commit()
    return row(w, used=0)


@router.post("/{wid}/admit")
def admit(wid: int, body: AdmitIn, user=Depends(require("admin", "nurse")), db=Depends(get_db)):
    w = get_or_404(db, Ward, wid, "Ward")
    p = get_or_404(db, Patient, body.patient_id, "Patient")
    if p.ward_id:
        raise HTTPException(409, f"{p.name} is already admitted to {p.ward.name}")
    used = db.scalar(select(func.count()).select_from(Patient).where(Patient.ward_id == wid))
    if used >= w.capacity:
        raise HTTPException(409, f"{w.name} is full")
    p.ward_id = wid
    log(db, user, "ward.admit", f"{p.name} to {w.name}")
    db.commit()
    return {"message": f"{p.name} admitted to {w.name}"}


@router.post("/discharge/{pid}")
def discharge(pid: int, user=Depends(require("admin", "nurse")), db=Depends(get_db)):
    p = get_or_404(db, Patient, pid, "Patient")
    if not p.ward_id:
        raise HTTPException(409, "Patient is not admitted")
    log(db, user, "ward.discharge", p.name)
    p.ward_id = None
    db.commit()
    return {"message": f"{p.name} discharged"}
