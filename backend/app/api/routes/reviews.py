from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.crud import create_item, delete_item, get_item, list_items, update_item
from app.core.database import get_db
from app.models.all_models import MonthlyReview, WeeklyReview
from app.schemas import (
    MonthlyReviewCreate,
    MonthlyReviewOut,
    MonthlyReviewUpdate,
    WeeklyReviewCreate,
    WeeklyReviewOut,
    WeeklyReviewUpdate,
)

router = APIRouter(tags=["reviews"])


@router.get("/reviews/weekly", response_model=list[WeeklyReviewOut])
def get_weekly_reviews(db: Session = Depends(get_db)):
    return db.query(WeeklyReview).order_by(WeeklyReview.period_start.desc()).all()


@router.post("/reviews/weekly", response_model=WeeklyReviewOut)
def post_weekly_review(body: WeeklyReviewCreate, db: Session = Depends(get_db)):
    return create_item(db, WeeklyReview, body)


@router.get("/reviews/weekly/{item_id}", response_model=WeeklyReviewOut)
def get_weekly_review(item_id: int, db: Session = Depends(get_db)):
    return get_item(db, WeeklyReview, item_id)


@router.put("/reviews/weekly/{item_id}", response_model=WeeklyReviewOut)
def put_weekly_review(item_id: int, body: WeeklyReviewUpdate, db: Session = Depends(get_db)):
    return update_item(db, WeeklyReview, item_id, body)


@router.delete("/reviews/weekly/{item_id}")
def del_weekly_review(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, WeeklyReview, item_id)


@router.get("/reviews/monthly", response_model=list[MonthlyReviewOut])
def get_monthly_reviews(db: Session = Depends(get_db)):
    return db.query(MonthlyReview).order_by(MonthlyReview.period_start.desc()).all()


@router.post("/reviews/monthly", response_model=MonthlyReviewOut)
def post_monthly_review(body: MonthlyReviewCreate, db: Session = Depends(get_db)):
    return create_item(db, MonthlyReview, body)


@router.get("/reviews/monthly/{item_id}", response_model=MonthlyReviewOut)
def get_monthly_review(item_id: int, db: Session = Depends(get_db)):
    return get_item(db, MonthlyReview, item_id)


@router.put("/reviews/monthly/{item_id}", response_model=MonthlyReviewOut)
def put_monthly_review(item_id: int, body: MonthlyReviewUpdate, db: Session = Depends(get_db)):
    return update_item(db, MonthlyReview, item_id, body)


@router.delete("/reviews/monthly/{item_id}")
def del_monthly_review(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, MonthlyReview, item_id)
