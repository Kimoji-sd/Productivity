"""Generic CRUD helpers for route modules."""

from typing import Any, Type

from fastapi import HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session


def list_items(db: Session, model: Type, filters: dict[str, Any] | None = None, order_by=None):
    q = db.query(model)
    if filters:
        for key, val in filters.items():
            if val is not None:
                q = q.filter(getattr(model, key) == val)
    if order_by is not None:
        q = q.order_by(order_by)
    return q.all()


def get_item(db: Session, model: Type, item_id: int):
    item = db.query(model).filter(model.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="Not found")
    return item


def create_item(db: Session, model: Type, schema: BaseModel):
    data = schema.model_dump()
    item = model(**data)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def update_item(db: Session, model: Type, item_id: int, schema: BaseModel):
    item = get_item(db, model, item_id)
    for key, val in schema.model_dump(exclude_unset=True).items():
        setattr(item, key, val)
    db.commit()
    db.refresh(item)
    return item


def delete_item(db: Session, model: Type, item_id: int):
    item = get_item(db, model, item_id)
    db.delete(item)
    db.commit()
    return {"ok": True}
