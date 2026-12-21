from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select

from ..core import get_db
from ..deps import get_or_404, log, require, row
from ..models import Task, User

router = APIRouter(prefix="/api/tasks", tags=["tasks"])


class TaskIn(BaseModel):
    text: str = Field(min_length=2, max_length=200)
    user_id: int | None = None


def tdict(t: Task) -> dict:
    return row(t, assignee=t.user.name)


def own(task: Task, user: User):
    if user.role != "admin" and task.user_id != user.id:
        raise HTTPException(403, "This task belongs to someone else")


@router.get("")
def list_tasks(user=Depends(require("admin", "nurse")), db=Depends(get_db)):
    stmt = select(Task).order_by(Task.done, Task.id.desc())
    if user.role != "admin":
        stmt = stmt.where(Task.user_id == user.id)
    return [tdict(t) for t in db.scalars(stmt).unique()]


@router.post("", status_code=201)
def create(body: TaskIn, user=Depends(require("admin", "nurse")), db=Depends(get_db)):
    owner = user.id
    if user.role == "admin" and body.user_id:
        owner = get_or_404(db, User, body.user_id, "User").id
    t = Task(text=body.text, user_id=owner)
    db.add(t)
    log(db, user, "task.create", body.text)
    db.commit()
    return tdict(t)


@router.post("/{tid}/toggle")
def toggle(tid: int, user=Depends(require("admin", "nurse")), db=Depends(get_db)):
    t = get_or_404(db, Task, tid, "Task")
    own(t, user)
    t.done = not t.done
    db.commit()
    return tdict(t)


@router.delete("/{tid}", status_code=204)
def delete(tid: int, user=Depends(require("admin", "nurse")), db=Depends(get_db)):
    t = get_or_404(db, Task, tid, "Task")
    own(t, user)
    db.delete(t)
    db.commit()
