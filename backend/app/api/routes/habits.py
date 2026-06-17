from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.crud import create_item, delete_item, get_item, list_items, update_item
from app.core.database import get_db
from app.models.all_models import Habit, HabitFriction, HabitLog
from app.schemas import (
    HabitCreate,
    HabitFrictionCreate,
    HabitFrictionOut,
    HabitLogCreate,
    HabitLogOut,
    HabitOut,
    HabitUpdate,
)

router = APIRouter(prefix="/habits", tags=["habits"])


@router.get("", response_model=list[HabitOut])
def get_habits(status: str | None = Query(None), db: Session = Depends(get_db)):
    return list_items(db, Habit, {"status": status})


@router.post("", response_model=HabitOut)
def post_habit(body: HabitCreate, db: Session = Depends(get_db)):
    return create_item(db, Habit, body)


@router.get("/{item_id}", response_model=HabitOut)
def get_habit(item_id: int, db: Session = Depends(get_db)):
    return get_item(db, Habit, item_id)


@router.put("/{item_id}", response_model=HabitOut)
def put_habit(item_id: int, body: HabitUpdate, db: Session = Depends(get_db)):
    return update_item(db, Habit, item_id, body)


@router.delete("/{item_id}")
def del_habit(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, Habit, item_id)


@router.get("/{habit_id}/logs", response_model=list[HabitLogOut])
def get_habit_logs(habit_id: int, db: Session = Depends(get_db)):
    return db.query(HabitLog).filter(HabitLog.habit_id == habit_id).order_by(HabitLog.log_date.desc()).all()


@router.post("/{habit_id}/logs", response_model=HabitLogOut)
def post_habit_log(habit_id: int, body: HabitLogCreate, db: Session = Depends(get_db)):
    return create_item(db, HabitLog, body.model_copy(update={"habit_id": habit_id}))


@router.get("/{habit_id}/frictions", response_model=list[HabitFrictionOut])
def get_habit_frictions(habit_id: int, db: Session = Depends(get_db)):
    return db.query(HabitFriction).filter(HabitFriction.habit_id == habit_id).all()


@router.post("/{habit_id}/frictions", response_model=HabitFrictionOut)
def post_habit_friction(habit_id: int, body: HabitFrictionCreate, db: Session = Depends(get_db)):
    return create_item(db, HabitFriction, body.model_copy(update={"habit_id": habit_id}))
