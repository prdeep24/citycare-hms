"""Config, database, password hashing and JWT helpers."""
import datetime as dt
import hashlib
import hmac
import os
import secrets

import jwt
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

DB_URL = os.getenv("DATABASE_URL", "sqlite:///./hms.db")
SECRET = os.getenv("SECRET_KEY", "dev-secret-change-me")
DEMO = os.getenv("DEMO_MODE", "true").lower() == "true"
TOKEN_HOURS = int(os.getenv("TOKEN_HOURS", "12"))
RESET_MINUTES = 10
ROLES = ("admin", "doctor", "receptionist", "nurse", "pharmacist", "lab")

engine = create_engine(
    DB_URL,
    pool_pre_ping=True,
    connect_args={"check_same_thread": False} if DB_URL.startswith("sqlite") else {},
)
SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)


def hash_password(pw: str) -> str:
    salt = secrets.token_hex(8)
    return f"{salt}${hashlib.pbkdf2_hmac('sha256', pw.encode(), salt.encode(), 120_000).hex()}"


def verify_password(pw: str, stored: str) -> bool:
    salt, h = stored.split("$")
    test = hashlib.pbkdf2_hmac("sha256", pw.encode(), salt.encode(), 120_000).hex()
    return hmac.compare_digest(test, h)


def hash_code(code: str) -> str:
    return hashlib.sha256(f"{SECRET}:{code}".encode()).hexdigest()


def make_token(user_id: int, role: str) -> str:
    exp = now() + dt.timedelta(hours=TOKEN_HOURS)
    return jwt.encode({"sub": str(user_id), "role": role, "exp": exp}, SECRET, algorithm="HS256")


def read_token(token: str) -> dict:
    return jwt.decode(token, SECRET, algorithms=["HS256"])
