from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .core import Base, SessionLocal, engine
from .routers import appointments, auth, billing, lab, misc, patients, pharmacy, tasks, users, wards
from .seed import seed

STATIC = Path(__file__).resolve().parent.parent / "static"


@asynccontextmanager
async def lifespan(_):
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed(db)
    yield


app = FastAPI(title="CityCare HMS API", version="1.0.0", lifespan=lifespan)
for r in (auth, users, patients, appointments, wards, billing, pharmacy, lab, tasks, misc):
    app.include_router(r.router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/", include_in_schema=False)
def index():
    return FileResponse(STATIC / "index.html")
