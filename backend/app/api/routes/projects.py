from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.crud import create_item, delete_item, get_item, list_items, update_item
from app.core.database import get_db
from app.models.all_models import Project
from app.schemas import ProjectCreate, ProjectOut, ProjectUpdate

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[ProjectOut])
def get_projects(status: str | None = Query(None), db: Session = Depends(get_db)):
    return list_items(db, Project, {"status": status}, Project.sort_order)


@router.post("", response_model=ProjectOut)
def post_project(body: ProjectCreate, db: Session = Depends(get_db)):
    return create_item(db, Project, body)


@router.get("/{item_id}", response_model=ProjectOut)
def get_project(item_id: int, db: Session = Depends(get_db)):
    return get_item(db, Project, item_id)


@router.put("/{item_id}", response_model=ProjectOut)
def put_project(item_id: int, body: ProjectUpdate, db: Session = Depends(get_db)):
    return update_item(db, Project, item_id, body)


@router.delete("/{item_id}")
def del_project(item_id: int, db: Session = Depends(get_db)):
    return delete_item(db, Project, item_id)
