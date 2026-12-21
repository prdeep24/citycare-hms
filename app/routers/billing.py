import csv
import io
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import BaseModel, Field
from sqlalchemy import select

from ..core import get_db, now
from ..deps import get_or_404, log, require, row
from ..models import Invoice, Patient

router = APIRouter(prefix="/api/invoices", tags=["billing"])
STAFF = ("admin", "receptionist")


class Item(BaseModel):
    desc: str = Field(min_length=1, max_length=100)
    amount: float = Field(gt=0, le=10_000_000)


class InvoiceIn(BaseModel):
    patient_id: int
    items: list[Item] = Field(min_length=1, max_length=30)


class PayIn(BaseModel):
    method: Literal["cash", "card", "upi", "insurance"] = "cash"


def idict(i: Invoice) -> dict:
    return row(i, number=f"INV-{1000 + i.id}", patient_name=i.patient.name, amount=round(sum(x["amount"] for x in i.items), 2))


@router.get("")
def list_invoices(_=Depends(require(*STAFF)), db=Depends(get_db)):
    return [idict(i) for i in db.scalars(select(Invoice).order_by(Invoice.id.desc())).unique()]


@router.post("", status_code=201)
def create_invoice(body: InvoiceIn, user=Depends(require(*STAFF)), db=Depends(get_db)):
    get_or_404(db, Patient, body.patient_id, "Patient")
    inv = Invoice(patient_id=body.patient_id, items=[x.model_dump() for x in body.items])
    db.add(inv)
    db.flush()
    log(db, user, "invoice.create", f"INV-{1000 + inv.id}")
    db.commit()
    return idict(inv)


@router.post("/{iid}/pay")
def pay(iid: int, body: PayIn, user=Depends(require(*STAFF)), db=Depends(get_db)):
    inv = get_or_404(db, Invoice, iid, "Invoice")
    if inv.status == "paid":
        raise HTTPException(409, "Invoice is already paid")
    inv.status, inv.method, inv.paid_at = "paid", body.method, now()
    log(db, user, "invoice.pay", f"INV-{1000 + inv.id} via {body.method}")
    db.commit()
    return idict(inv)


@router.delete("/{iid}", status_code=204)
def delete_invoice(iid: int, user=Depends(require("admin")), db=Depends(get_db)):
    inv = get_or_404(db, Invoice, iid, "Invoice")
    log(db, user, "invoice.delete", f"INV-{1000 + inv.id}")
    db.delete(inv)
    db.commit()


@router.get("/export.csv")
def export_csv(_=Depends(require(*STAFF)), db=Depends(get_db)):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["Invoice", "Patient", "Amount", "Status", "Method", "Created", "Paid"])
    for i in db.scalars(select(Invoice).order_by(Invoice.id)).unique():
        d = idict(i)
        w.writerow([d["number"], d["patient_name"], d["amount"], d["status"], d["method"] or "", d["created_at"], d["paid_at"] or ""])
    return Response(buf.getvalue(), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=invoices.csv"})
