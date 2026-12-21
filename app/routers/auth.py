import datetime as dt
import secrets

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select

from ..core import DEMO, RESET_MINUTES, get_db, hash_code, hash_password, make_token, now, verify_password
from ..deps import current_user, log, row
from ..mail import send_mail
from ..models import ResetCode, User
from ..seed import DEMO_USERS

router = APIRouter(prefix="/api/auth", tags=["auth"])
MAX_FAILS = 5


class LoginIn(BaseModel):
    username: str
    password: str


class ForgotIn(BaseModel):
    username: str


class ResetIn(BaseModel):
    username: str
    code: str
    new_password: str = Field(min_length=6, max_length=100)


class ChangeIn(BaseModel):
    current_password: str
    new_password: str = Field(min_length=6, max_length=100)


def find(db, username: str):
    return db.scalar(select(User).where(User.username == username.strip().lower()))


@router.post("/login")
def login(body: LoginIn, db=Depends(get_db)):
    user = find(db, body.username)
    if user and user.locked_until and user.locked_until > now():
        raise HTTPException(429, "Too many failed attempts. Try again in a few minutes.")
    if not user or not verify_password(body.password, user.password_hash):
        if user:
            user.failed += 1
            if user.failed >= MAX_FAILS:
                user.locked_until, user.failed = now() + dt.timedelta(minutes=5), 0
            db.commit()
        raise HTTPException(401, "Invalid username or password")
    if not user.active:
        raise HTTPException(403, "This account is disabled")
    user.failed, user.locked_until = 0, None
    log(db, user, "auth.login")
    db.commit()
    return {"token": make_token(user.id, user.role), "user": row(user)}


@router.get("/me")
def me(user=Depends(current_user)):
    return row(user)


@router.get("/demo")
def demo_accounts():
    return {"enabled": DEMO, "accounts": [dict(role=r, username=u, password=p, name=n) for u, p, n, r, *_ in DEMO_USERS] if DEMO else []}


@router.post("/forgot")
def forgot(body: ForgotIn, db=Depends(get_db)):
    user = find(db, body.username)
    out = {"message": "If the account exists, a verification code has been generated."}
    if not user or not user.active:
        return out
    for old in db.scalars(select(ResetCode).where(ResetCode.user_id == user.id, ResetCode.used == False)):  # noqa: E712
        old.used = True
    code = f"{secrets.randbelow(10**6):06d}"
    db.add(ResetCode(user_id=user.id, code_hash=hash_code(code), expires_at=now() + dt.timedelta(minutes=RESET_MINUTES)))
    log(db, user, "auth.forgot")
    db.commit()
    send_mail(user.email, "Your CityCare verification code", f"Your code is {code}. It expires in {RESET_MINUTES} minutes.")
    if DEMO:
        out["demo_code"] = code
    return out


@router.post("/reset")
def reset(body: ResetIn, db=Depends(get_db)):
    user = find(db, body.username)
    rc = user and db.scalar(
        select(ResetCode).where(ResetCode.user_id == user.id, ResetCode.used == False)  # noqa: E712
        .order_by(ResetCode.id.desc())
    )
    if not rc or rc.expires_at < now() or rc.attempts >= MAX_FAILS:
        raise HTTPException(400, "Code expired or invalid. Request a new code.")
    rc.attempts += 1
    if rc.code_hash != hash_code(body.code.strip()):
        db.commit()
        raise HTTPException(400, "Wrong verification code")
    rc.used = True
    user.password_hash = hash_password(body.new_password)
    user.failed, user.locked_until = 0, None
    log(db, user, "auth.reset_password")
    db.commit()
    return {"message": "Password updated"}


@router.post("/change-password")
def change_password(body: ChangeIn, user=Depends(current_user), db=Depends(get_db)):
    if not verify_password(body.current_password, user.password_hash):
        raise HTTPException(400, "Current password is wrong")
    user.password_hash = hash_password(body.new_password)
    log(db, user, "auth.change_password")
    db.commit()
    return {"message": "Password changed"}
