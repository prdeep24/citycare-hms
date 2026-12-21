from typing import Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select

from ..core import get_db
from ..deps import get_or_404, log, require, row
from ..models import LabTest, Patient

router = APIRouter(prefix="/api/lab", tags=["lab"])


class LabIn(BaseModel):
    patient_id: int
    test: str = Field(min_length=2, max_length=100)


class LabPatch(BaseModel):
    status: Literal["pending", "in progress", "completed"] | None = None
    result: str | None = Field(None, max_length=2000)


def ldict(t: LabTest) -> dict:
    return row(t, patient_name=t.patient.name, number=f"LAB-{1000 + t.id}")


@router.get("")
def list_tests(_=Depends(require("admin", "doctor", "lab", "nurse")), db=Depends(get_db)):
    return [ldict(t) for t in db.scalars(select(LabTest).order_by(LabTest.id.desc())).unique()]


@router.post("", status_code=201)
def order(body: LabIn, user=Depends(require("admin", "doctor", "lab")), db=Depends(get_db)):
    get_or_404(db, Patient, body.patient_id, "Patient")
    t = LabTest(**body.model_dump())
    db.add(t)
    db.flush()
    log(db, user, "lab.order", f"{body.test} for PT-{1000 + body.patient_id}")
    db.commit()
    return ldict(t)


@router.patch("/{tid}")
def update(tid: int, body: LabPatch, user=Depends(require("admin", "lab")), db=Depends(get_db)):
    t = get_or_404(db, LabTest, tid, "Lab test")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(t, k, v)
    if t.result and t.status == "pending":
        t.status = "completed"
    log(db, user, "lab.update", f"LAB-{1000 + t.id} {t.status}")
    db.commit()
    return ldict(t)


@router.delete("/{tid}", status_code=204)
def delete(tid: int, user=Depends(require("admin")), db=Depends(get_db)):
    t = get_or_404(db, LabTest, tid, "Lab test")
    log(db, user, "lab.delete", f"LAB-{1000 + t.id}")
    db.delete(t)
    db.commit()
