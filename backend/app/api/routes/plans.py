from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.crud import create_item, delete_item, get_item, list_items, update_item
from app.core.database import get_db
from app.models.all_models import DailyPlan, FocusBlock, WeeklyPlan
from app.schemas import (
    DailyPlanCreate,
    DailyPlanOut,
    DailyPlanUpdate,
    FocusBlockCreate,
    FocusBlockOut,
    FocusBlockUpdate,
    WeeklyPlanCreate,
    WeeklyPlanOut,
    WeeklyPlanUpdate,
)

router = APIRouter(tags=["plans"])


@router.get("/plans/daily", response_model=list[DailyPlanOut])
def get_daily_plans(db: Session = Depends(get_db)):
    return db.query(DailyPlan).order_by(DailyPlan.date.desc()).all()


@router.post("/plans/daily", response_model=DailyPlanOut)
def post_daily_plan(body: DailyPlanCreate, db: Session = Depends(get_db)):
    return create_item(db, DailyPlan, body)


@router.get("/plans/daily/{item_id}", response_model=DailyPlanOut)
def get_daily_plan(item_id: int, db: Session = Depends(get_db)):
    return get_item(db, DailyPlan, item_id)


@router.put("/plans/daily/{item_id}", response_model=DailyPlanOut)
def put_daily_plan(item_id: int, body: DailyPlanUpdate, db: Session = Depends(get_db)):
    return update_item(db, DailyPlan, item_id, body)


@router.delete("/plans/daily/{item_id}")
def del_daily_plan(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, DailyPlan, item_id)


@router.get("/plans/weekly", response_model=list[WeeklyPlanOut])
def get_weekly_plans(db: Session = Depends(get_db)):
    return db.query(WeeklyPlan).order_by(WeeklyPlan.week_start.desc()).all()


@router.post("/plans/weekly", response_model=WeeklyPlanOut)
def post_weekly_plan(body: WeeklyPlanCreate, db: Session = Depends(get_db)):
    return create_item(db, WeeklyPlan, body)


@router.get("/plans/weekly/{item_id}", response_model=WeeklyPlanOut)
def get_weekly_plan(item_id: int, db: Session = Depends(get_db)):
    return get_item(db, WeeklyPlan, item_id)


@router.put("/plans/weekly/{item_id}", response_model=WeeklyPlanOut)
def put_weekly_plan(item_id: int, body: WeeklyPlanUpdate, db: Session = Depends(get_db)):
    return update_item(db, WeeklyPlan, item_id, body)


@router.delete("/plans/weekly/{item_id}")
def del_weekly_plan(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, WeeklyPlan, item_id)


@router.get("/focus-blocks", response_model=list[FocusBlockOut])
def get_focus_blocks(db: Session = Depends(get_db)):
    return list_items(db, FocusBlock)


@router.post("/focus-blocks", response_model=FocusBlockOut)
def post_focus_block(body: FocusBlockCreate, db: Session = Depends(get_db)):
    return create_item(db, FocusBlock, body)


@router.put("/focus-blocks/{item_id}", response_model=FocusBlockOut)
def put_focus_block(item_id: int, body: FocusBlockUpdate, db: Session = Depends(get_db)):
    return update_item(db, FocusBlock, item_id, body)


@router.delete("/focus-blocks/{item_id}")
def del_focus_block(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, FocusBlock, item_id)
