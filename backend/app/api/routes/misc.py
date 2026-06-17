from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.crud import create_item, delete_item, get_item, list_items, update_item
from app.core.database import get_db
from app.models.all_models import InboxItem, Memory, Routine, SomedayIdea
from app.schemas import (
    InboxItemCreate,
    InboxItemOut,
    InboxItemUpdate,
    MemoryCreate,
    MemoryOut,
    MemoryUpdate,
    RoutineCreate,
    RoutineOut,
    RoutineUpdate,
    SomedayIdeaCreate,
    SomedayIdeaOut,
    SomedayIdeaUpdate,
)

router = APIRouter(tags=["misc"])


@router.get("/inbox", response_model=list[InboxItemOut])
def get_inbox(db: Session = Depends(get_db)):
    return db.query(InboxItem).order_by(InboxItem.created_at.desc()).all()


@router.post("/inbox", response_model=InboxItemOut)
def post_inbox(body: InboxItemCreate, db: Session = Depends(get_db)):
    return create_item(db, InboxItem, body)


@router.put("/inbox/{item_id}", response_model=InboxItemOut)
def put_inbox(item_id: int, body: InboxItemUpdate, db: Session = Depends(get_db)):
    return update_item(db, InboxItem, item_id, body)


@router.delete("/inbox/{item_id}")
def del_inbox(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, InboxItem, item_id)


@router.get("/routines", response_model=list[RoutineOut])
def get_routines(type: str | None = Query(None), db: Session = Depends(get_db)):
    return list_items(db, Routine, {"type": type}, Routine.step_order)


@router.post("/routines", response_model=RoutineOut)
def post_routine(body: RoutineCreate, db: Session = Depends(get_db)):
    return create_item(db, Routine, body)


@router.put("/routines/{item_id}", response_model=RoutineOut)
def put_routine(item_id: int, body: RoutineUpdate, db: Session = Depends(get_db)):
    return update_item(db, Routine, item_id, body)


@router.delete("/routines/{item_id}")
def del_routine(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, Routine, item_id)


@router.get("/someday", response_model=list[SomedayIdeaOut])
def get_someday(db: Session = Depends(get_db)):
    return db.query(SomedayIdea).order_by(SomedayIdea.created_at.desc()).all()


@router.post("/someday", response_model=SomedayIdeaOut)
def post_someday(body: SomedayIdeaCreate, db: Session = Depends(get_db)):
    return create_item(db, SomedayIdea, body)


@router.put("/someday/{item_id}", response_model=SomedayIdeaOut)
def put_someday(item_id: int, body: SomedayIdeaUpdate, db: Session = Depends(get_db)):
    return update_item(db, SomedayIdea, item_id, body)


@router.delete("/someday/{item_id}")
def del_someday(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, SomedayIdea, item_id)


@router.get("/memory", response_model=list[MemoryOut])
def get_memory(db: Session = Depends(get_db)):
    return db.query(Memory).order_by(Memory.category, Memory.key).all()


@router.post("/memory", response_model=MemoryOut)
def post_memory(body: MemoryCreate, db: Session = Depends(get_db)):
    existing = db.query(Memory).filter(Memory.key == body.key).first()
    if existing:
        return update_item(db, Memory, existing.id, MemoryUpdate(value=body.value, category=body.category))
    return create_item(db, Memory, body)


@router.put("/memory/{item_id}", response_model=MemoryOut)
def put_memory(item_id: int, body: MemoryUpdate, db: Session = Depends(get_db)):
    return update_item(db, Memory, item_id, body)


@router.delete("/memory/{item_id}")
def del_memory(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, Memory, item_id)
