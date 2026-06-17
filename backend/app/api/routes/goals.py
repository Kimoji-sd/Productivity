from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.crud import create_item, delete_item, get_item, list_items, update_item
from app.core.database import get_db
from app.models.all_models import Goal
from app.schemas import GoalCreate, GoalOut, GoalUpdate

router = APIRouter(prefix="/goals", tags=["goals"])


@router.get("", response_model=list[GoalOut])
def get_goals(status: str | None = Query(None), db: Session = Depends(get_db)):
    return list_items(db, Goal, {"status": status}, Goal.sort_order)


@router.post("", response_model=GoalOut)
def post_goal(body: GoalCreate, db: Session = Depends(get_db)):
    return create_item(db, Goal, body)


@router.get("/{item_id}", response_model=GoalOut)
def get_goal(item_id: int, db: Session = Depends(get_db)):
    return get_item(db, Goal, item_id)


@router.put("/{item_id}", response_model=GoalOut)
def put_goal(item_id: int, body: GoalUpdate, db: Session = Depends(get_db)):
    return update_item(db, Goal, item_id, body)


@router.delete("/{item_id}")
def del_goal(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, Goal, item_id)
