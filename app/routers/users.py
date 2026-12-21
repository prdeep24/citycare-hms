from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select

from ..core import get_db, hash_password
from ..deps import current_user, get_or_404, log, require, row
from ..models import User

router = APIRouter(prefix="/api", tags=["users"])
Role = Literal["admin", "doctor", "receptionist", "nurse", "pharmacist", "lab"]


class UserIn(BaseModel):
    username: str = Field(min_length=3, max_length=50, pattern=r"^[A-Za-z0-9_.-]+$")
    name: str = Field(min_length=2, max_length=100)
    email: str | None = None
    role: Role
    password: str = Field(min_length=6, max_length=100)
    specialty: str | None = None


class UserPatch(BaseModel):
    name: str | None = None
    email: str | None = None
    active: bool | None = None
    specialty: str | None = None
    password: str | None = Field(None, min_length=6, max_length=100)


@router.get("/users")
def list_users(_=Depends(require("admin")), db=Depends(get_db)):
    return [row(u) for u in db.scalars(select(User).order_by(User.id))]


@router.post("/users", status_code=201)
def create_user(body: UserIn, admin=Depends(require("admin")), db=Depends(get_db)):
    username = body.username.lower()
    if db.scalar(select(User).where(User.username == username)):
        raise HTTPException(409, "Username already taken")
    user = User(username=username, name=body.name, email=body.email, role=body.role,
                specialty=body.specialty, password_hash=hash_password(body.password))
    db.add(user)
    log(db, admin, "user.create", f"{username} ({body.role})")
    db.commit()
    return row(user)


@router.patch("/users/{user_id}")
def patch_user(user_id: int, body: UserPatch, admin=Depends(require("admin")), db=Depends(get_db)):
    user = get_or_404(db, User, user_id, "User")
    data = body.model_dump(exclude_unset=True)
    if data.get("active") is False and user.id == admin.id:
        raise HTTPException(400, "You cannot disable your own account")
    if "password" in data:
        user.password_hash = hash_password(data.pop("password"))
        log(db, admin, "user.reset_password", user.username)
    for k, v in data.items():
        setattr(user, k, v)
    log(db, admin, "user.update", user.username)
    db.commit()
    return row(user)


@router.get("/doctors")
def doctors(_=Depends(current_user), db=Depends(get_db)):
    q = select(User).where(User.role == "doctor", User.active == True).order_by(User.name)  # noqa: E712
    return [row(u) for u in db.scalars(q)]


class Avail(BaseModel):
    availability: Literal["available", "rounds", "in surgery", "off duty"]


@router.patch("/doctors/{doctor_id}/availability")
def set_availability(doctor_id: int, body: Avail, user=Depends(current_user), db=Depends(get_db)):
    doc = get_or_404(db, User, doctor_id, "Doctor")
    if doc.role != "doctor":
        raise HTTPException(400, "Not a doctor")
    if user.role != "admin" and user.id != doc.id:
        raise HTTPException(403, "Your role cannot do this")
    doc.availability = body.availability
    db.commit()
    return row(doc)
