from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.crud import create_item, delete_item, get_item, list_items, update_item
from app.core.database import get_db
from app.models.all_models import Distraction, FocusSession
from app.schemas import (
    DistractionCreate,
    DistractionOut,
    DistractionUpdate,
    FocusSessionCreate,
    FocusSessionOut,
    FocusSessionUpdate,
)

router = APIRouter(tags=["focus"])


@router.get("/focus-sessions", response_model=list[FocusSessionOut])
def get_focus_sessions(db: Session = Depends(get_db)):
    return db.query(FocusSession).order_by(FocusSession.started_at.desc()).all()


@router.post("/focus-sessions", response_model=FocusSessionOut)
def post_focus_session(body: FocusSessionCreate, db: Session = Depends(get_db)):
    return create_item(db, FocusSession, body)


@router.get("/focus-sessions/{item_id}", response_model=FocusSessionOut)
def get_focus_session(item_id: int, db: Session = Depends(get_db)):
    return get_item(db, FocusSession, item_id)


@router.put("/focus-sessions/{item_id}", response_model=FocusSessionOut)
def put_focus_session(item_id: int, body: FocusSessionUpdate, db: Session = Depends(get_db)):
    return update_item(db, FocusSession, item_id, body)


@router.delete("/focus-sessions/{item_id}")
def del_focus_session(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, FocusSession, item_id)


@router.get("/distractions", response_model=list[DistractionOut])
def get_distractions(db: Session = Depends(get_db)):
    return db.query(Distraction).order_by(Distraction.occurred_at.desc()).all()


@router.post("/distractions", response_model=DistractionOut)
def post_distraction(body: DistractionCreate, db: Session = Depends(get_db)):
    return create_item(db, Distraction, body)


@router.put("/distractions/{item_id}", response_model=DistractionOut)
def put_distraction(item_id: int, body: DistractionUpdate, db: Session = Depends(get_db)):
    return update_item(db, Distraction, item_id, body)


@router.delete("/distractions/{item_id}")
def del_distraction(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, Distraction, item_id)
