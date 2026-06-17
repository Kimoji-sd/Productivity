"""Normalize AI operation payloads before execution."""

from __future__ import annotations

import re
from typing import Any

from sqlalchemy.orm import Session

from app.models.all_models import Habit

HABIT_FIELDS = {"name", "trigger_desc", "min_version", "why_matters", "status", "current_streak", "best_streak"}
FRICTION_FIELDS = {"description", "countermeasure", "occurred_at", "habit_id", "habit_name"}

INBOX_CONTENT_ALIASES = ("content", "title", "text", "message", "body", "item", "note", "description")
SOMEDAY_CONTENT_ALIASES = ("title", "idea", "text", "name", "description", "raw_content")
LIST_DATA_KEYS = ("items", "contents", "ideas", "entries", "list")


def _find_habit_by_hint(db: Session, data: dict, condition: dict) -> Habit | None:
    from app.services.operation_executor import _find_by_text

    for key in ("name", "habit_name", "habit", "title"):
        hint = condition.get(key) or data.get(key)
        if hint:
            habit = _find_by_text(db, Habit, "name", str(hint))
            if habit:
                return habit
    return None


def _looks_like_habit_payload(data: dict) -> bool:
    return bool(HABIT_FIELDS & set(data.keys())) and "key" not in data


def _looks_like_friction_payload(data: dict) -> bool:
    return bool({"description", "countermeasure"} & set(data.keys())) and "key" not in data


def _alias_table_fields(table: str, data: dict) -> dict:
    data = dict(data)
    if table == "inbox_item" and not data.get("raw_content"):
        for key in INBOX_CONTENT_ALIASES:
            if data.get(key):
                data["raw_content"] = data[key]
                break
    if table == "someday_idea" and not data.get("content"):
        for key in SOMEDAY_CONTENT_ALIASES:
            if data.get(key):
                data["content"] = data[key]
                break
    if table == "task" and not data.get("title"):
        for key in ("content", "name", "description"):
            if data.get(key):
                data["title"] = data[key]
                break
    return data


def _split_text_items(text: str) -> list[str]:
    if not text or not isinstance(text, str):
        return []
    lines = re.split(r"[\n\r]+", text.strip())
    items: list[str] = []
    for line in lines:
        cleaned = re.sub(r"^\d+[\.\)、]\s*", "", line.strip())
        cleaned = re.sub(r"^[-*•]\s*", "", cleaned)
        if cleaned:
            items.append(cleaned)
    if len(items) > 1:
        return items
    for sep in (";", "；", "|"):
        if sep in text:
            parts = [p.strip() for p in text.split(sep) if p.strip()]
            if len(parts) > 1:
                return parts
    return []


def _split_into_creates(op: dict, table: str, base_data: dict, items: list[Any]) -> list[dict]:
    creates: list[dict] = []
    content_key = "raw_content" if table == "inbox_item" else "content"
    for item in items:
        data = dict(base_data)
        for list_key in LIST_DATA_KEYS:
            data.pop(list_key, None)
        if isinstance(item, str):
            data[content_key] = item
        elif isinstance(item, dict):
            data.update(item)
            data = _alias_table_fields(table, data)
        if data.get(content_key):
            creates.append({**op, "data": data})
    return creates


def _expand_multi_create(op: dict) -> list[dict]:
    table = op.get("target_table")
    action = op.get("action")
    if action != "create" or table not in ("inbox_item", "someday_idea"):
        return [op]

    data = dict(op.get("data") or {})
    for list_key in LIST_DATA_KEYS:
        items = data.get(list_key)
        if isinstance(items, list) and items:
            expanded = _split_into_creates(op, table, data, items)
            if expanded:
                return expanded

    content_key = "raw_content" if table == "inbox_item" else "content"
    val = data.get(content_key)
    if isinstance(val, list):
        expanded = _split_into_creates(op, table, data, val)
        if expanded:
            return expanded
    if isinstance(val, str):
        parts = _split_text_items(val)
        if len(parts) > 1:
            expanded = _split_into_creates(op, table, data, parts)
            if expanded:
                return expanded

    return [op]


def _looks_like_waiting_task(data: dict) -> bool:
    if data.get("waiting_on") or data.get("list_type") == "waiting":
        return True
    text = str(data.get("content") or data.get("title") or "")
    if not text:
        return False
    if any(w in text for w in ("承诺", "答应", "委托", "fulfilled", "delegated")):
        if not data.get("waiting_on"):
            return False
    waiting_patterns = (
        r"等.{0,30}(发|回复|提供|给我|确认)",
        r"等待.{0,20}(同事|小王|他人|房东|HR)",
        r"等.{0,10}(Excel|邮件|数据|反馈)",
    )
    return any(re.search(p, text) for p in waiting_patterns)


def _commitment_to_waiting_task(op: dict) -> dict | None:
    if op.get("target_table") != "commitment" or op.get("action") not in ("create", "update"):
        return None
    data = dict(op.get("data") or {})
    if not _looks_like_waiting_task(data):
        return None

    content = str(data.get("content") or data.get("title") or "等待他人")
    waiting_on = data.get("waiting_on") or content
    title = data.get("title") or content
    if len(title) > 120:
        title = title[:117] + "..."

    return {
        **op,
        "target_table": "task",
        "data": {
            "title": title,
            "list_type": "waiting",
            "waiting_on": waiting_on,
        },
        "condition": dict(op.get("condition") or {}),
    }


def normalize_operations(db: Session, operations: list[dict]) -> list[dict]:
    deduped = _dedupe_memory_ops(operations)
    normalized: list[dict] = []
    for op in deduped:
        base = _normalize_one(db, op)
        for item in _expand_multi_create(base):
            table = item.get("target_table", "")
            data = _alias_table_fields(table, dict(item.get("data") or {}))
            normalized.append({**item, "data": data})
    return normalized


def _dedupe_memory_ops(operations: list[dict]) -> list[dict]:
    """Keep last memory op per key in the same batch to avoid unique constraint errors."""
    memory_last: dict[str, dict] = {}
    result: list[dict] = []
    for op in operations:
        if op.get("target_table") == "memory" and op.get("action") in ("create", "update"):
            key = (op.get("data") or {}).get("key") or (op.get("condition") or {}).get("key")
            if key:
                memory_last[str(key)] = op
                continue
        result.append(op)
    result.extend(memory_last.values())
    return result


def _redirect_memory_habit_kv(db: Session, data: dict, condition: dict) -> dict | None:
    from app.services.operation_executor import _find_by_text

    key = str(data.get("key") or "")
    value = data.get("value")
    if not key or value is None:
        return None

    habit = _find_habit_by_hint(db, data, condition)
    if not habit:
        for hint in ("健身", "关屏幕", "习惯"):
            if hint in key:
                habit = _find_by_text(db, Habit, "name", hint)
                if habit:
                    break
    if not habit:
        return None

    fields: dict[str, Any] = {}
    lowered = key.lower()
    if "trigger" in lowered or "触发" in key:
        fields["trigger_desc"] = str(value)
    elif "min" in lowered or "最小" in key:
        fields["min_version"] = str(value)
    elif "why" in lowered or "意义" in key:
        fields["why_matters"] = str(value)
    elif "name" in lowered:
        fields["name"] = str(value)
    else:
        fields["trigger_desc"] = str(value)

    return {
        "action": "update",
        "target_table": "habit",
        "condition": {"id": habit.id},
        "data": fields,
    }


def _normalize_one(db: Session, op: dict) -> dict:
    redirected_task = _commitment_to_waiting_task(op)
    if redirected_task:
        op = redirected_task

    table = op.get("target_table")
    action = op.get("action")
    data = _alias_table_fields(table or "", dict(op.get("data") or {}))
    condition = dict(op.get("condition") or {})

    if table != "memory":
        return {**op, "data": data, "condition": condition}

    if action == "create" and _looks_like_habit_payload(data):
        return {
            **op,
            "target_table": "habit",
            "data": {k: v for k, v in data.items() if k in HABIT_FIELDS},
            "condition": condition,
        }

    if action in ("create", "update") and _looks_like_friction_payload(data):
        habit = _find_habit_by_hint(db, data, condition)
        friction_data = {k: v for k, v in data.items() if k in FRICTION_FIELDS and k not in ("habit_name", "habit")}
        new_condition = dict(condition)
        if habit:
            new_condition["habit_id"] = habit.id
        elif data.get("habit_name") or condition.get("habit_name"):
            new_condition["habit_name"] = data.get("habit_name") or condition.get("habit_name")
        return {
            **op,
            "target_table": "habit_friction",
            "action": "create",
            "data": friction_data,
            "condition": new_condition,
        }

    if action == "update" and _looks_like_habit_payload(data):
        habit = _find_habit_by_hint(db, data, condition)
        if habit:
            return {
                **op,
                "target_table": "habit",
                "condition": {"id": habit.id},
                "data": {k: v for k, v in data.items() if k in HABIT_FIELDS},
            }

    if action == "update" and "key" in data:
        kv_redirect = _redirect_memory_habit_kv(db, data, condition)
        if kv_redirect:
            return kv_redirect

    key = str(data.get("key") or condition.get("key") or "")
    if action in ("create", "update") and key and not key.strip():
        data.pop("key", None)

    if action == "create" and "key" in data and isinstance(data["key"], str):
        data["key"] = _slug_memory_key(data["key"])

    return {**op, "data": data, "condition": condition}


def _slug_memory_key(key: str) -> str:
    key = key.strip()
    key = re.sub(r"\s+", "_", key)
    return key[:64] if key else key
