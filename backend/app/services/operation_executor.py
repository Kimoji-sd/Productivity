"""Validate and execute AI operation instructions against SQLite."""

import re
from datetime import date, datetime, timedelta
from typing import Any

from sqlalchemy.orm import Session

from app.models.all_models import (
    Commitment,
    DailyPlan,
    Distraction,
    FocusBlock,
    FocusSession,
    Goal,
    Habit,
    HabitFriction,
    HabitLog,
    InboxItem,
    Memory,
    MonthlyReview,
    Project,
    Routine,
    SomedayIdea,
    Task,
    WeeklyPlan,
    WeeklyReview,
)

TABLE_MAP = {
    "goal": Goal,
    "project": Project,
    "task": Task,
    "habit": Habit,
    "habit_log": HabitLog,
    "habit_friction": HabitFriction,
    "commitment": Commitment,
    "daily_plan": DailyPlan,
    "weekly_plan": WeeklyPlan,
    "focus_block": FocusBlock,
    "focus_session": FocusSession,
    "distraction": Distraction,
    "weekly_review": WeeklyReview,
    "monthly_review": MonthlyReview,
    "routine": Routine,
    "inbox_item": InboxItem,
    "someday_idea": SomedayIdea,
    "memory": Memory,
}

TABLE_TO_MODULE = {
    "goal": "goals",
    "project": "projects",
    "task": "tasks",
    "habit": "habits",
    "habit_log": "habits",
    "habit_friction": "habits",
    "commitment": "commitments",
    "daily_plan": "planning",
    "weekly_plan": "planning",
    "focus_block": "planning",
    "focus_session": "focus",
    "distraction": "focus",
    "weekly_review": "reviews",
    "monthly_review": "reviews",
    "routine": "routines",
    "inbox_item": "inbox",
    "someday_idea": "someday",
    "memory": "memory",
}

DATE_FIELDS = {
    "deadline", "due_date", "log_date", "occurred_at", "date", "week_start",
    "period_start", "follow_up_date", "check_in_date",
}
DATETIME_FIELDS = {"completed_at", "started_at"}
BOOL_FIELDS = {"is_completed", "completed", "is_active"}

CREATE_REQUIRED_FIELDS: dict[str, tuple[str, ...]] = {
    "goal": ("title",),
    "project": ("title",),
    "task": ("title",),
    "habit": ("name",),
    "habit_log": ("habit_id",),
    "habit_friction": ("habit_id",),
    "commitment": ("content",),
    "daily_plan": ("date",),
    "weekly_plan": ("week_start",),
    "weekly_review": ("period_start",),
    "monthly_review": ("period_start",),
    "inbox_item": ("raw_content",),
    "routine": ("type",),
    "someday_idea": ("content",),
    "memory": ("key",),
}

TEXT_LOOKUP_FIELD: dict[str, str] = {
    "goal": "title",
    "project": "title",
    "task": "title",
    "habit": "name",
    "memory": "key",
    "commitment": "content",
    "inbox_item": "raw_content",
    "someday_idea": "content",
}

DATE_LOOKUP_FIELD: dict[str, str] = {
    "daily_plan": "date",
    "weekly_plan": "week_start",
    "weekly_review": "period_start",
    "monthly_review": "period_start",
}

UPSERT_ON_CREATE: dict[str, tuple[str, ...]] = {
    "memory": ("key",),
    "daily_plan": ("date",),
    "weekly_plan": ("week_start",),
    "weekly_review": ("period_start",),
    "monthly_review": ("period_start",),
    "habit_log": ("habit_id", "log_date"),
}

VIRTUAL_FIELDS = {"habit_name", "habit", "title_hint", "name_hint"}


def _week_start(d: date) -> date:
    return d - timedelta(days=d.weekday())


def _month_start(d: date) -> date:
    return d.replace(day=1)


def _coerce_value(key: str, val: Any) -> Any:
    if val is None:
        return None
    if key in DATE_FIELDS and isinstance(val, str):
        lowered = val.strip().lower()
        today = date.today()
        if lowered in ("today", "今天", "今日"):
            return today
        if lowered in ("tomorrow", "明天"):
            return today + timedelta(days=1)
        if lowered in ("yesterday", "昨天"):
            return today - timedelta(days=1)
        return date.fromisoformat(val[:10])
    if key in DATETIME_FIELDS and isinstance(val, str):
        lowered = val.strip().lower()
        if lowered in ("today", "今天", "今日"):
            return datetime.combine(date.today(), datetime.min.time())
        return datetime.fromisoformat(val.replace("Z", "+00:00"))
    if key in BOOL_FIELDS:
        if isinstance(val, bool):
            return val
        if isinstance(val, str):
            return val.strip().lower() in ("true", "1", "yes", "是", "完成", "已完成", "done")
    return val


def _filter_fields(model, data: dict) -> dict:
    allowed = {c.key for c in model.__table__.columns} - {"id", "created_at", "updated_at"}
    return {k: _coerce_value(k, v) for k, v in data.items() if k in allowed and v is not None}


def _validate_create(table: str, data: dict) -> None:
    required = CREATE_REQUIRED_FIELDS.get(table, ())
    missing = [field for field in required if not data.get(field)]
    if missing:
        raise ValueError(f"{table} create 缺少必填字段: {', '.join(missing)}")


def _lookup_value(condition: dict, data: dict, *keys: str) -> Any:
    for key in keys:
        if condition.get(key) is not None:
            return condition.get(key)
        if data.get(key) is not None:
            return data.get(key)
    return None


def _tokenize_query(value: str) -> list[str]:
    parts = re.split(r'[，。、；：\s「」『』"\'\[\]()]+', value)
    return [p for p in parts if len(p) >= 2]


def _rank_rows(rows: list, field: str | None = None):
    if not rows:
        return None
    if hasattr(rows[0], "updated_at"):
        rows.sort(key=lambda row: row.updated_at, reverse=True)
    else:
        rows.sort(key=lambda row: row.id, reverse=True)
    return rows[0]


def _find_by_text(db: Session, model, field: str, value: str):
    if not value or not isinstance(value, str):
        return None
    col = getattr(model, field)
    exact = db.query(model).filter(col == value).first()
    if exact:
        return exact

    matches = db.query(model).filter(col.contains(value)).all()
    if matches:
        return _rank_rows(matches)

    reverse: list = []
    for row in db.query(model).all():
        cell = getattr(row, field, None)
        if cell and str(cell) in value:
            reverse.append(row)
    if reverse:
        return _rank_rows(reverse)

    candidates: list = []
    for token in _tokenize_query(value):
        candidates.extend(db.query(model).filter(col.contains(token)).all())
    if candidates:
        seen: set[int] = set()
        unique = []
        for row in candidates:
            if row.id not in seen:
                seen.add(row.id)
                unique.append(row)
        return _rank_rows(unique)

    return None


def _find_task(db: Session, condition: dict, data: dict):
    from app.models.all_models import Task

    for field in ("title", "waiting_on"):
        raw = _lookup_value(condition, data, field, "content")
        if raw:
            item = _find_by_text(db, Task, field, str(raw))
            if item:
                return item
    return None


def _find_project(db: Session, condition: dict, data: dict):
    from app.models.all_models import Project

    raw = _lookup_value(condition, data, "title", "name", "content")
    if raw:
        item = _find_by_text(db, Project, "title", str(raw))
        if item:
            return item
        for row in db.query(Project).filter(Project.status == "waiting").all():
            if row.title and (row.title in str(raw) or str(raw) in row.title):
                return row
    return None


def _find_commitment(db: Session, condition: dict, data: dict):
    from app.models.all_models import Commitment

    raw = _lookup_value(condition, data, "content", "title", "target_person")
    if raw:
        item = _find_by_text(db, Commitment, "content", str(raw))
        if item:
            return item
        for row in db.query(Commitment).all():
            if row.content and (row.content in str(raw) or str(raw) in row.content):
                return row
            if row.target_person and str(row.target_person) in str(raw):
                return row
    return None


def _memory_in_session(db: Session, key: str):
    existing = db.query(Memory).filter(Memory.key == key).first()
    if existing:
        return existing
    for obj in db.new:
        if isinstance(obj, Memory) and obj.key == key:
            return obj
    return None


def _resolve_habit_id(db: Session, condition: dict, data: dict) -> int | None:
    habit_id = _lookup_value(condition, data, "habit_id")
    if habit_id:
        return int(habit_id)
    habit_name = _lookup_value(condition, data, "habit_name", "habit", "name")
    if habit_name:
        habit = _find_by_text(db, Habit, "name", str(habit_name))
        if habit:
            return habit.id
    return None


def _apply_create_defaults(table: str, filtered: dict, raw_data: dict, db: Session) -> dict:
    today = date.today()

    if table == "habit_log":
        if not filtered.get("log_date"):
            filtered["log_date"] = today
        if not filtered.get("habit_id"):
            habit_id = _resolve_habit_id(db, {}, raw_data)
            if habit_id:
                filtered["habit_id"] = habit_id

    if table == "habit_friction":
        if not filtered.get("habit_id"):
            habit_id = _resolve_habit_id(db, {}, raw_data)
            if habit_id:
                filtered["habit_id"] = habit_id
        if not filtered.get("occurred_at"):
            filtered["occurred_at"] = today

    if table == "daily_plan" and not filtered.get("date"):
        filtered["date"] = today

    if table == "weekly_plan" and not filtered.get("week_start"):
        filtered["week_start"] = _week_start(today)

    if table == "weekly_review" and not filtered.get("period_start"):
        filtered["period_start"] = _week_start(today)

    if table == "monthly_review" and not filtered.get("period_start"):
        filtered["period_start"] = _month_start(today)

    return filtered


def _find_existing_for_upsert(db: Session, model, table: str, filtered: dict):
    keys = UPSERT_ON_CREATE.get(table, ())
    if not keys:
        return None
    query = db.query(model)
    for key in keys:
        val = filtered.get(key)
        if val is None:
            return None
        query = query.filter(getattr(model, key) == val)
    existing = query.first()
    if existing:
        return existing
    for obj in db.new:
        if not isinstance(obj, model):
            continue
        if all(getattr(obj, key, None) == filtered.get(key) for key in keys):
            return obj
    return None


def _upsert_row(existing, filtered: dict) -> None:
    for key, val in filtered.items():
        setattr(existing, key, val)


def _fallback_singleton(db: Session, table: str):
    """When AI omits condition, apply to the only matching row if unambiguous."""
    if table == "project":
        waiting = db.query(Project).filter(Project.status == "waiting").all()
        if len(waiting) == 1:
            return waiting[0]
    if table == "task":
        waiting = db.query(Task).filter(Task.list_type == "waiting").all()
        if len(waiting) == 1:
            return waiting[0]
    if table == "commitment":
        open_items = db.query(Commitment).filter(Commitment.status.in_(("pending", "open"))).all()
        if len(open_items) == 1:
            return open_items[0]
    if table == "habit":
        active = db.query(Habit).filter(Habit.status == "active").all()
        if len(active) == 1:
            return active[0]
    return None


def _find_item(db: Session, model, table: str, condition: dict, data: dict):
    item_id = condition.get("id") or data.get("id")
    if item_id:
        item = db.query(model).filter(model.id == int(item_id)).first()
        if item:
            return item
        raise ValueError(f"{table} id={item_id} 不存在")

    if table in ("habit_log", "habit_friction"):
        habit_id = _resolve_habit_id(db, condition, data)
        if table == "habit_log":
            log_date = _lookup_value(condition, data, "log_date")
            if log_date:
                log_date = _coerce_value("log_date", log_date)
            else:
                log_date = date.today()
            if habit_id:
                item = (
                    db.query(HabitLog)
                    .filter(HabitLog.habit_id == habit_id, HabitLog.log_date == log_date)
                    .first()
                )
                if item:
                    return item
        if habit_id:
            frictions = (
                db.query(HabitFriction)
                .filter(HabitFriction.habit_id == habit_id)
                .order_by(HabitFriction.id.desc())
                .all()
            )
            if frictions:
                return frictions[0]

    date_field = DATE_LOOKUP_FIELD.get(table)
    if date_field:
        raw = _lookup_value(condition, data, date_field)
        if raw:
            val = _coerce_value(date_field, raw)
            item = db.query(model).filter(getattr(model, date_field) == val).first()
            if item:
                return item

    text_field = TEXT_LOOKUP_FIELD.get(table)
    if text_field:
        raw = _lookup_value(condition, data, text_field, "title", "name", "key", "content")
        if raw:
            item = _find_by_text(db, model, text_field, str(raw))
            if item:
                return item

    if table == "task":
        item = _find_task(db, condition, data)
        if item:
            return item
    if table == "project":
        item = _find_project(db, condition, data)
        if item:
            return item
    if table == "commitment":
        item = _find_commitment(db, condition, data)
        if item:
            return item
    if table == "habit":
        raw = _lookup_value(condition, data, "name", "habit_name", "habit", "title")
        if raw:
            item = _find_by_text(db, Habit, "name", str(raw))
            if item:
                return item

    if table == "daily_plan":
        today_plan = db.query(DailyPlan).filter(DailyPlan.date == date.today()).first()
        if today_plan:
            return today_plan

    item = _fallback_singleton(db, table)
    if item:
        return item

    raise ValueError(
        f"{table} update/delete 需要 condition.id，或提供可识别的 "
        f"{TEXT_LOOKUP_FIELD.get(table) or DATE_LOOKUP_FIELD.get(table) or 'habit_id/log_date'}"
    )


class OperationExecutor:
    def __init__(self, db: Session):
        self.db = db
        self.updated_modules: set[str] = set()
        self.pending_deletes: list[dict] = []

    def execute_all(self, operations: list[dict], skip_deletes: bool = False) -> None:
        if len(operations) > 10:
            raise ValueError("operations 超过 10 条上限")

        try:
            for op in operations:
                action = op.get("action")
                table = op.get("target_table")
                if table not in TABLE_MAP:
                    continue
                if action == "delete" and skip_deletes:
                    self.pending_deletes.append(op)
                    continue
                self._execute_one(action, table, op.get("data", {}), op.get("condition", {}))
                self.db.flush()
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

    def _execute_one(self, action: str, table: str, data: dict, condition: dict):
        model = TABLE_MAP[table]
        module = TABLE_TO_MODULE[table]
        self.updated_modules.add(module)

        if action == "query":
            return

        if action == "create":
            filtered = _filter_fields(model, data)
            filtered = _apply_create_defaults(table, filtered, data, self.db)
            _validate_create(table, filtered)

            existing = _find_existing_for_upsert(self.db, model, table, filtered)
            if existing:
                _upsert_row(existing, filtered)
                return

            if table == "memory" and "key" in filtered:
                mem = _memory_in_session(self.db, filtered["key"])
                if mem:
                    _upsert_row(mem, filtered)
                    return

            self.db.add(model(**filtered))
            return

        if action == "update" and table == "memory":
            filtered = _filter_fields(model, data)
            key = filtered.get("key") or condition.get("key") or data.get("key")
            if not key:
                raise ValueError("memory update 需要 key")
            filtered["key"] = _coerce_value("key", key)
            mem = _memory_in_session(self.db, filtered["key"])
            if mem:
                _upsert_row(mem, filtered)
            else:
                _validate_create(table, filtered)
                self.db.add(Memory(**filtered))
            return

        if action == "update" and table == "daily_plan":
            filtered = _filter_fields(model, data)
            try:
                item = _find_item(self.db, model, table, condition, data)
            except ValueError:
                item = self.db.query(DailyPlan).filter(DailyPlan.date == date.today()).first()
                if not item:
                    create_data = {"date": date.today(), **filtered}
                    _validate_create(table, create_data)
                    item = DailyPlan(**create_data)
                    self.db.add(item)
                    self.db.flush()
            for key, val in filtered.items():
                setattr(item, key, val)
            return

        item = _find_item(self.db, model, table, condition, data)

        if action == "update":
            for key, val in _filter_fields(model, data).items():
                setattr(item, key, val)
        elif action == "delete":
            self.db.delete(item)
        else:
            raise ValueError(f"未知 action: {action}")
