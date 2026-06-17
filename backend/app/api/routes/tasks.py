from datetime import datetime

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.crud import create_item, delete_item, get_item, list_items, update_item
from app.core.database import get_db
from app.models.all_models import Task
from app.schemas import TaskCreate, TaskOut, TaskUpdate

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskOut])
def get_tasks(
    list_type: str | None = Query(None),
    project_id: int | None = Query(None),
    db: Session = Depends(get_db),
):
    q = db.query(Task)
    if list_type:
        q = q.filter(Task.list_type == list_type)
    if project_id:
        q = q.filter(Task.project_id == project_id)
    return q.order_by(Task.sort_order).all()


@router.post("", response_model=TaskOut)
def post_task(body: TaskCreate, db: Session = Depends(get_db)):
    return create_item(db, Task, body)


@router.get("/{item_id}", response_model=TaskOut)
def get_task(item_id: int, db: Session = Depends(get_db)):
    return get_item(db, Task, item_id)


@router.put("/{item_id}", response_model=TaskOut)
def put_task(item_id: int, body: TaskUpdate, db: Session = Depends(get_db)):
    data = body.model_dump(exclude_unset=True)
    if data.get("list_type") == "done" and "completed_at" not in data:
        data["completed_at"] = datetime.utcnow()
    return update_item(db, Task, item_id, TaskUpdate(**data))


@router.delete("/{item_id}")
def del_task(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, Task, item_id)
