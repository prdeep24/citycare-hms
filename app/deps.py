import datetime as dt

import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

from .core import get_db, read_token
from .models import Audit, User

bearer = HTTPBearer(auto_error=False)
HIDDEN = {"password_hash", "failed", "locked_until"}


def current_user(cred=Depends(bearer), db=Depends(get_db)) -> User:
    if not cred:
        raise HTTPException(401, "Not authenticated")
    try:
        data = read_token(cred.credentials)
    except jwt.PyJWTError:
        raise HTTPException(401, "Invalid or expired token")
    user = db.get(User, int(data["sub"]))
    if not user or not user.active:
        raise HTTPException(401, "Account unavailable")
    return user


def require(*roles):
    def dep(user: User = Depends(current_user)) -> User:
        if user.role not in roles:
            raise HTTPException(403, "Your role cannot do this")
        return user
    return dep


def row(obj, **extra) -> dict:
    out = {}
    for c in obj.__table__.columns:
        if c.name in HIDDEN:
            continue
        v = getattr(obj, c.name)
        out[c.name] = v.isoformat() if isinstance(v, (dt.datetime, dt.date)) else v
    out.update(extra)
    return out


def log(db, user, action: str, detail: str = ""):
    db.add(Audit(user_id=user.id if user else None, action=action, detail=detail[:200]))


def get_or_404(db, model, obj_id: int, label: str = "Record"):
    obj = db.get(model, obj_id)
    if not obj:
        raise HTTPException(404, f"{label} not found")
    return obj
