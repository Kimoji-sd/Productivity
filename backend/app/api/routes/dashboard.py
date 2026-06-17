from datetime import date, datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models.all_models import (
    Commitment,
    FocusSession,
    Goal,
    Habit,
    HabitLog,
    InboxItem,
    Project,
    Task,
)

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def _week_start(d: date | None = None) -> date:
    d = d or date.today()
    return d - timedelta(days=d.weekday())


@router.get("")
def get_dashboard(db: Session = Depends(get_db)):
    today = date.today()
    week_start = _week_start(today)

    top_goal = (
        db.query(Goal)
        .filter(Goal.status == "active")
        .order_by(Goal.sort_order)
        .first()
    )
    active_projects_count = db.query(Project).filter(Project.status == "active").count()

    must_ship_tasks = (
        db.query(Task)
        .filter(Task.priority == "must_ship", Task.list_type != "done")
        .order_by(Task.sort_order)
        .limit(3)
        .all()
    )

    risks = []
    active_goals = db.query(Goal).filter(Goal.status == "active").all()
    for g in active_goals:
        task_count = db.query(Task).filter(Task.goal_id == g.id, Task.list_type != "done").count()
        if task_count == 0:
            risks.append({"type": "goal_no_tasks", "message": f"目标「{g.title}」无关联任务", "goal_id": g.id})

    stale_threshold = datetime.utcnow() - timedelta(days=7)
    stale_projects = db.query(Project).filter(
        Project.status == "active", Project.updated_at < stale_threshold
    ).all()
    for p in stale_projects:
        risks.append({"type": "stale_project", "message": f"项目「{p.title}」超过 7 天未更新", "project_id": p.id})

    upcoming_commitments = (
        db.query(Commitment)
        .filter(Commitment.status == "pending", Commitment.deadline != None)  # noqa: E711
        .filter(Commitment.deadline <= today + timedelta(days=3))
        .all()
    )
    for c in upcoming_commitments:
        risks.append({"type": "commitment_due", "message": f"承诺临近截止：{c.content[:40]}", "commitment_id": c.id})

    week_tasks = db.query(Task).filter(Task.list_type == "this_week").all()
    done_tasks = [t for t in week_tasks if t.list_type == "done" or t.completed_at]
    burndown_planned = []
    burndown_actual = []
    for i in range(7):
        day = week_start + timedelta(days=i)
        burndown_planned.append({"date": day.isoformat(), "count": max(len(week_tasks) - i, 0)})
        completed_by_day = sum(
            1 for t in week_tasks if t.completed_at and t.completed_at.date() <= day
        )
        burndown_actual.append({"date": day.isoformat(), "count": completed_by_day})

    thirty_days_ago = today - timedelta(days=30)
    habit_logs = (
        db.query(HabitLog.log_date, func.count(HabitLog.id))
        .filter(HabitLog.log_date >= thirty_days_ago, HabitLog.completed == True)  # noqa: E712
        .group_by(HabitLog.log_date)
        .all()
    )
    habit_heatmap = [{"date": d.isoformat(), "count": c} for d, c in habit_logs]

    total_projects = db.query(Project).count()
    done_projects = db.query(Project).filter(Project.status == "done").count()
    total_tasks = db.query(Task).count()
    done_task_count = db.query(Task).filter(Task.list_type == "done").count()

    energy_rows = (
        db.query(Task.energy_required, func.count(Task.id))
        .filter(Task.list_type != "done")
        .group_by(Task.energy_required)
        .all()
    )
    energy_distribution = {"high": 0, "medium": 0, "low": 0}
    for e, c in energy_rows:
        if e in energy_distribution:
            energy_distribution[e] = c

    week_sessions = (
        db.query(FocusSession)
        .filter(FocusSession.started_at >= datetime.combine(week_start, datetime.min.time()))
        .all()
    )
    focus_minutes = sum(s.actual_minutes or 0 for s in week_sessions)

    return {
        "focus": {
            "top_goal": {
                "id": top_goal.id,
                "title": top_goal.title,
                "why": top_goal.why,
            }
            if top_goal
            else None,
            "active_projects_count": active_projects_count,
        },
        "must_ship_tasks": [
            {"id": t.id, "title": t.title, "due_date": t.due_date.isoformat() if t.due_date else None}
            for t in must_ship_tasks
        ],
        "risks": risks,
        "charts": {
            "burndown": {"planned": burndown_planned, "actual": burndown_actual},
            "habit_heatmap": habit_heatmap,
            "project_rings": {
                "projects": {"done": done_projects, "total": total_projects},
                "tasks": {"done": done_task_count, "total": total_tasks},
            },
            "energy_distribution": energy_distribution,
        },
        "quick_stats": {
            "inbox_pending": db.query(InboxItem).filter(InboxItem.triage_status == "uncategorized").count(),
            "today_tasks": db.query(Task)
            .filter(Task.due_date == today, Task.list_type != "done")
            .count(),
            "active_habits": db.query(Habit).filter(Habit.status == "active").count(),
            "focus_minutes_this_week": focus_minutes,
        },
    }
