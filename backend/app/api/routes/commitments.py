from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.crud import create_item, delete_item, get_item, list_items, update_item
from app.core.database import get_db
from app.models.all_models import Commitment
from app.schemas import CommitmentCreate, CommitmentOut, CommitmentUpdate

router = APIRouter(prefix="/commitments", tags=["commitments"])


@router.get("", response_model=list[CommitmentOut])
def get_commitments(commitment_type: str | None = Query(None), db: Session = Depends(get_db)):
    filters = {}
    if commitment_type:
        filters["commitment_type"] = commitment_type
    return list_items(db, Commitment, filters or None)


@router.post("", response_model=CommitmentOut)
def post_commitment(body: CommitmentCreate, db: Session = Depends(get_db)):
    return create_item(db, Commitment, body)


@router.get("/{item_id}", response_model=CommitmentOut)
def get_commitment(item_id: int, db: Session = Depends(get_db)):
    return get_item(db, Commitment, item_id)


@router.put("/{item_id}", response_model=CommitmentOut)
def put_commitment(item_id: int, body: CommitmentUpdate, db: Session = Depends(get_db)):
    return update_item(db, Commitment, item_id, body)


@router.delete("/{item_id}")
def del_commitment(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, Commitment, item_id)
