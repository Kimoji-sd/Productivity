from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class ORMBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --- Goal ---
class GoalCreate(BaseModel):
    title: str
    why: str | None = None
    deadline: date | None = None
    current_milestone: str | None = None
    status: str = "active"
    sort_order: int = 0


class GoalUpdate(BaseModel):
    title: str | None = None
    why: str | None = None
    deadline: date | None = None
    current_milestone: str | None = None
    status: str | None = None
    sort_order: int | None = None


class GoalOut(GoalCreate, ORMBase):
    id: int
    created_at: datetime
    updated_at: datetime


# --- Project ---
class ProjectCreate(BaseModel):
    title: str
    goal_id: int | None = None
    owner: str | None = None
    deadline: date | None = None
    status: str = "active"
    waiting_on: str | None = None
    follow_up_date: date | None = None
    next_action: str | None = None
    sort_order: int = 0


class ProjectUpdate(BaseModel):
    title: str | None = None
    goal_id: int | None = None
    owner: str | None = None
    deadline: date | None = None
    status: str | None = None
    waiting_on: str | None = None
    follow_up_date: date | None = None
    next_action: str | None = None
    sort_order: int | None = None


class ProjectOut(ProjectCreate, ORMBase):
    id: int
    created_at: datetime
    updated_at: datetime


# --- Task ---
class TaskCreate(BaseModel):
    title: str
    project_id: int | None = None
    goal_id: int | None = None
    list_type: str = "next_actions"
    waiting_on: str | None = None
    priority: str | None = None
    due_date: date | None = None
    energy_required: str | None = None
    sort_order: int = 0


class TaskUpdate(BaseModel):
    title: str | None = None
    project_id: int | None = None
    goal_id: int | None = None
    list_type: str | None = None
    waiting_on: str | None = None
    priority: str | None = None
    due_date: date | None = None
    energy_required: str | None = None
    sort_order: int | None = None
    completed_at: datetime | None = None


class TaskOut(TaskCreate, ORMBase):
    id: int
    completed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


# --- Habit ---
class HabitCreate(BaseModel):
    name: str
    trigger_desc: str | None = None
    min_version: str | None = None
    why_matters: str | None = None
    status: str = "active"


class HabitUpdate(BaseModel):
    name: str | None = None
    trigger_desc: str | None = None
    min_version: str | None = None
    why_matters: str | None = None
    status: str | None = None
    current_streak: int | None = None
    best_streak: int | None = None


class HabitOut(HabitCreate, ORMBase):
    id: int
    current_streak: int = 0
    best_streak: int = 0
    created_at: datetime
    updated_at: datetime


class HabitLogCreate(BaseModel):
    habit_id: int
    log_date: date
    completed: bool = True
    note: str | None = None


class HabitLogOut(HabitLogCreate, ORMBase):
    id: int


class HabitFrictionCreate(BaseModel):
    habit_id: int
    description: str | None = None
    occurred_at: date | None = None
    countermeasure: str | None = None


class HabitFrictionOut(HabitFrictionCreate, ORMBase):
    id: int


# --- Commitment ---
class CommitmentCreate(BaseModel):
    content: str
    commitment_type: str = "promise"
    target_person: str | None = None
    delegated_to: str | None = None
    deadline: date | None = None
    check_in_date: date | None = None
    status: str = "pending"


class CommitmentUpdate(BaseModel):
    content: str | None = None
    commitment_type: str | None = None
    target_person: str | None = None
    delegated_to: str | None = None
    deadline: date | None = None
    check_in_date: date | None = None
    status: str | None = None


class CommitmentOut(CommitmentCreate, ORMBase):
    id: int
    created_at: datetime
    updated_at: datetime


# --- Plans ---
class DailyPlanCreate(BaseModel):
    date: date
    must_win: str | None = None
    top3: str | None = None
    protected_focus: str | None = None
    is_completed: bool = False


class DailyPlanUpdate(BaseModel):
    must_win: str | None = None
    top3: str | None = None
    protected_focus: str | None = None
    is_completed: bool | None = None


class DailyPlanOut(DailyPlanCreate, ORMBase):
    id: int
    created_at: datetime
    updated_at: datetime


class WeeklyPlanCreate(BaseModel):
    week_start: date
    outcomes: str | None = None
    protected_time: str | None = None
    constraints: str | None = None


class WeeklyPlanUpdate(BaseModel):
    outcomes: str | None = None
    protected_time: str | None = None
    constraints: str | None = None


class WeeklyPlanOut(WeeklyPlanCreate, ORMBase):
    id: int
    created_at: datetime
    updated_at: datetime


class FocusBlockCreate(BaseModel):
    weekly_plan_id: int | None = None
    purpose: str | None = None
    best_window: str | None = None
    recovery_after: str | None = None
    day_of_week: int | None = None


class FocusBlockUpdate(BaseModel):
    weekly_plan_id: int | None = None
    purpose: str | None = None
    best_window: str | None = None
    recovery_after: str | None = None
    day_of_week: int | None = None


class FocusBlockOut(FocusBlockCreate, ORMBase):
    id: int


# --- Focus ---
class FocusSessionCreate(BaseModel):
    target: str | None = None
    planned_minutes: int | None = None
    actual_minutes: int | None = None
    result: str | None = None
    started_at: datetime | None = None


class FocusSessionUpdate(BaseModel):
    target: str | None = None
    planned_minutes: int | None = None
    actual_minutes: int | None = None
    result: str | None = None
    started_at: datetime | None = None


class FocusSessionOut(FocusSessionCreate, ORMBase):
    id: int


class DistractionCreate(BaseModel):
    trigger: str | None = None
    pattern: str | None = None
    countermeasure: str | None = None
    occurred_at: datetime | None = None


class DistractionUpdate(BaseModel):
    trigger: str | None = None
    pattern: str | None = None
    countermeasure: str | None = None
    occurred_at: datetime | None = None


class DistractionOut(DistractionCreate, ORMBase):
    id: int


# --- Reviews ---
class WeeklyReviewCreate(BaseModel):
    period_start: date
    wins: str | None = None
    stalled: str | None = None
    to_drop: str | None = None
    next_focus: str | None = None


class WeeklyReviewUpdate(BaseModel):
    wins: str | None = None
    stalled: str | None = None
    to_drop: str | None = None
    next_focus: str | None = None


class WeeklyReviewOut(WeeklyReviewCreate, ORMBase):
    id: int
    created_at: datetime


class MonthlyReviewCreate(BaseModel):
    period_start: date
    wins: str | None = None
    patterns: str | None = None
    changes_next: str | None = None


class MonthlyReviewUpdate(BaseModel):
    wins: str | None = None
    patterns: str | None = None
    changes_next: str | None = None


class MonthlyReviewOut(MonthlyReviewCreate, ORMBase):
    id: int
    created_at: datetime


# --- Inbox / Routine / Someday / Memory ---
class InboxItemCreate(BaseModel):
    raw_content: str
    triage_status: str = "uncategorized"
    triage_target_id: int | None = None
    triage_target_table: str | None = None


class InboxItemUpdate(BaseModel):
    raw_content: str | None = None
    triage_status: str | None = None
    triage_target_id: int | None = None
    triage_target_table: str | None = None


class InboxItemOut(InboxItemCreate, ORMBase):
    id: int
    created_at: datetime


class RoutineCreate(BaseModel):
    type: str
    step_order: int | None = None
    content: str | None = None
    is_active: bool = True


class RoutineUpdate(BaseModel):
    type: str | None = None
    step_order: int | None = None
    content: str | None = None
    is_active: bool | None = None


class RoutineOut(RoutineCreate, ORMBase):
    id: int


class SomedayIdeaCreate(BaseModel):
    content: str
    category: str = "idea"


class SomedayIdeaUpdate(BaseModel):
    content: str | None = None
    category: str | None = None


class SomedayIdeaOut(SomedayIdeaCreate, ORMBase):
    id: int
    created_at: datetime


class MemoryCreate(BaseModel):
    key: str
    value: str | None = None
    category: str | None = None


class MemoryUpdate(BaseModel):
    value: str | None = None
    category: str | None = None


class MemoryOut(MemoryCreate, ORMBase):
    id: int
    updated_at: datetime


# --- Chat ---
class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    history: list[ChatMessage] = []
    situation: str | None = None
    quick_query: str | None = None


class SituationOut(BaseModel):
    id: str
    label: str


class QuickQueryOut(BaseModel):
    id: str
    label: str
    message: str


class DiagnosisOut(BaseModel):
    bottleneck: str | None = None
    framework_used: str | None = None
    traps_avoided: list[str] = []


class ChatResponse(BaseModel):
    reply: str
    updated_modules: list[str] = []
    diagnosis: DiagnosisOut | None = None
    pending_deletes: list[dict[str, Any]] = []


class OperationItem(BaseModel):
    action: str
    target_table: str
    data: dict[str, Any] = {}
    condition: dict[str, Any] = {}


class OperationsPayload(BaseModel):
    reply: str
    operations: list[OperationItem] = []
    diagnosis: DiagnosisOut | None = None
