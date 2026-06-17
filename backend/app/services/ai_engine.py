"""LLM call and chat orchestration."""

import json
import re
from typing import Any

import httpx
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.schemas import ChatMessage, ChatResponse, DiagnosisOut, OperationsPayload
from app.services.context_builder import build_system_prompt
from app.services.operation_executor import OperationExecutor
from app.services.operation_normalizer import normalize_operations

_chat_lock = False


def _extract_json(text: str) -> dict[str, Any]:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


def _format_upstream_error(exc: httpx.HTTPStatusError) -> str:
    status = exc.response.status_code
    detail = ""
    try:
        payload = exc.response.json()
        error = payload.get("error") if isinstance(payload, dict) else None
        if isinstance(error, dict):
            code = error.get("code")
            message = error.get("message")
            if code == "Arrearage":
                return "AI 服务不可用：DashScope 账号欠费（Arrearage），请先充值后重试。"
            if message:
                detail = str(message)
    except Exception:
        detail = ""

    if detail:
        return f"AI 服务请求失败（HTTP {status}）：{detail}"
    return f"AI 服务请求失败（HTTP {status}），请检查 API Key 与模型配置。"


async def call_llm(system_prompt: str, history: list[ChatMessage], user_message: str) -> str:
    if not settings.llm_api_key:
        return json.dumps(
            {
                "reply": "LLM 未配置。请在 backend/.env 中设置 LLM_API_KEY、LLM_BASE_URL、LLM_MODEL。",
                "operations": [],
                "diagnosis": None,
            },
            ensure_ascii=False,
        )

    messages = [{"role": "system", "content": system_prompt}]
    for msg in history[-settings.llm_max_history_messages :]:
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": user_message})

    timeout = httpx.Timeout(settings.llm_timeout, connect=10.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        resp = await client.post(
            f"{settings.llm_base_url.rstrip('/')}/chat/completions",
            headers={"Authorization": f"Bearer {settings.llm_api_key}"},
            json={
                "model": settings.llm_model,
                "messages": messages,
                "temperature": 0.3,
                "max_tokens": settings.llm_max_tokens,
                "response_format": {"type": "json_object"},
            },
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]


async def process_chat(
    db: Session,
    message: str,
    history: list[ChatMessage],
    situation: str | None = None,
    quick_query: str | None = None,
) -> ChatResponse:
    global _chat_lock
    if _chat_lock:
        return ChatResponse(reply="正在处理中，请稍后重试", updated_modules=[], diagnosis=None)

    _chat_lock = True
    try:
        system_prompt = build_system_prompt(db, message, situation, quick_query)
        raw = await call_llm(system_prompt, history, message)

        try:
            parsed = _extract_json(raw)
            payload = OperationsPayload(**parsed)
        except Exception:
            return ChatResponse(
                reply="抱歉，我无法处理这个请求，请换个方式描述",
                updated_modules=[],
                diagnosis=None,
            )

        executor = OperationExecutor(db)
        non_delete_ops = [
            op.model_dump() for op in payload.operations if op.action != "delete"
        ]
        delete_ops = [op.model_dump() for op in payload.operations if op.action == "delete"]
        non_delete_ops = normalize_operations(db, non_delete_ops)
        delete_ops = normalize_operations(db, delete_ops)

        diagnosis = payload.diagnosis
        if isinstance(diagnosis, DiagnosisOut):
            diag_out = diagnosis
        elif isinstance(diagnosis, dict):
            diag_out = DiagnosisOut(**diagnosis)
        else:
            diag_out = None

        if non_delete_ops:
            try:
                executor.execute_all(non_delete_ops)
            except (ValueError, IntegrityError, SQLAlchemyError) as exc:
                return ChatResponse(
                    reply=f"{payload.reply}\n\n（数据写入失败：{exc}，请重试或换个说法）",
                    updated_modules=[],
                    diagnosis=diag_out,
                )

        pending_deletes = delete_ops

        return ChatResponse(
            reply=payload.reply,
            updated_modules=sorted(executor.updated_modules),
            diagnosis=diag_out,
            pending_deletes=pending_deletes,
        )
    except httpx.TimeoutException:
        return ChatResponse(reply="正在处理中，请稍后重试", updated_modules=[], diagnosis=None)
    except httpx.HTTPStatusError as exc:
        return ChatResponse(
            reply=_format_upstream_error(exc),
            updated_modules=[],
            diagnosis=None,
        )
    finally:
        _chat_lock = False


def execute_confirmed_deletes(db: Session, operations: list[dict]) -> list[str]:
    executor = OperationExecutor(db)
    executor.execute_all(operations, skip_deletes=False)
    return sorted(executor.updated_modules)
