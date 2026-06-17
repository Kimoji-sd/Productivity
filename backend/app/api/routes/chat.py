from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas import ChatRequest, ChatResponse, QuickQueryOut, SituationOut
from app.services.ai_engine import execute_confirmed_deletes, process_chat
from app.services.context_builder import list_situations
from app.services.quick_queries import list_quick_queries

router = APIRouter(prefix="/chat", tags=["chat"])


class ConfirmDeletesRequest(BaseModel):
    operations: list[dict]


@router.get("/quick-queries", response_model=list[QuickQueryOut])
def get_quick_queries():
    return list_quick_queries()


@router.get("/situations", response_model=list[SituationOut])
def get_situations():
    return list_situations()


@router.post("", response_model=ChatResponse)
async def chat(body: ChatRequest, db: Session = Depends(get_db)):
    return await process_chat(db, body.message, body.history, body.situation, body.quick_query)


@router.post("/confirm-deletes")
def confirm_deletes(body: ConfirmDeletesRequest, db: Session = Depends(get_db)):
    try:
        modules = execute_confirmed_deletes(db, body.operations)
        return {"ok": True, "updated_modules": modules}
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"删除执行失败: {exc}") from exc
