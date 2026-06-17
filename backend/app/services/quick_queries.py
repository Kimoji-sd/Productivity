"""Preset quick queries and shortcut context for AI chat."""

from datetime import date, datetime, timedelta
from typing import Callable

from sqlalchemy.orm import Session

from app.models.all_models import (
    Commitment,
    DailyPlan,
    FocusSession,
    Goal,
    Habit,
    HabitFriction,
    InboxItem,
    Memory,
    Project,
    Routine,
    Task,
    WeeklyPlan,
    WeeklyReview,
)

QuickQueryDef = dict[str, str | Callable[[Session], str]]

QUICK_QUERIES: dict[str, QuickQueryDef] = {
    "setup": {
        "label": "设置我的生产力系统",
        "message": "设置我的生产力系统",
        "instruction": """
用户触发了「设置生产力系统」快捷操作。请：
1. 用中文简要说明本 Web App 的模块结构（目标、项目、任务、习惯、规划、回顾、承诺、专注、日常程序、收件箱、暂存想法、个人设置）。
2. 检查下方「系统基线快照」：若数据为空或极少，通过 operations 创建最小可用基线（例如 1 个活跃目标、1 个项目、2–3 条 next_actions 任务、今日 daily_plan、1 条 memory 工作风格占位）；若已有数据，说明现状并建议下一步完善项，勿重复创建。
3. reply 中给出清晰的上手步骤，operations 只写入有具体内容的记录。
""",
        "context": "_context_setup",
    },
    "focus": {
        "label": "我应该专注什么？",
        "message": "我应该专注什么？",
        "instruction": """
用户触发了「专注优先级」快捷操作。请：
1. 综合下方「专注优先级快照」（仪表盘焦点、必交付任务、承诺、今日计划、深度工作记录）。
2. 在 reply 中给出 1–3 项最高优先级建议，说明理由与建议的下一步行动。
3. 若明显缺少 next_action，可 create 1–2 条具体 task；勿空泛激励。diagnosis.bottleneck 与 framework_used 尽量填写。
""",
        "context": "_context_focus",
    },
    "plan_week": {
        "label": "帮我规划一周",
        "message": "帮我规划一周",
        "instruction": """
用户触发了「周规划」快捷操作。请：
1. 阅读下方「周规划快照」（目标、项目、承诺、习惯、个人设置中的精力/约束、现有 weekly_plan）。
2. 更新或 create weekly_plan（week_start 为本周一），填写 outcomes、protected_time、constraints。
3. 将 3–5 项关键任务设为 list_type=this_week；必要时 create/update daily_plan 与 focus_block。
4. reply 总结本周成果定义与 protected time，operations 不超过 10 条。
""",
        "context": "_context_plan_week",
    },
    "overwhelmed": {
        "label": "我感到不堪重负",
        "message": "我感到不堪重负",
        "instruction": """
用户触发了「过载分流」快捷操作。请：
1. 阅读下方「过载分流快照」（全部待办列表、承诺、收件箱、本周任务）。
2. 诊断 bottleneck（通常为 overload 或 unclear_actions）。
3. 通过 update 将非紧急任务移至 waiting 或降低优先级；delete 仅用于明显重复项且慎用。
4. 重置 3–5 条清晰的 next_actions（list_type=next_actions）；reply 说明削减了什么、现在应先做什么。
""",
        "context": "_context_overwhelmed",
    },
    "goal_to_plan": {
        "label": "把这个目标转化为计划",
        "message": "帮我把当前最优先的活跃目标转化为计划（项目、里程碑、下一步行动）",
        "instruction": """
用户触发了「目标转计划」快捷操作。请：
1. 从下方「目标转计划快照」选取最优先的 active 目标（若多个则选 sort_order 最前或用户上下文中的目标）。
2. 若无关联 project，create project 并关联 goal_id；将 current_milestone 写入 goal 或 project。
3. create 2–5 条可执行的 task（next_actions 或 this_week），关联 goal_id/project_id。
4. reply 说明目标→项目→里程碑→任务的拆解；若无法确定目标，先询问用户确认再写入。
""",
        "context": "_context_goal_to_plan",
    },
    "weekly_review": {
        "label": "做周回顾",
        "message": "做周回顾",
        "instruction": """
用户触发了「周回顾」快捷操作。请：
1. 阅读下方「周回顾快照」（本周任务完成情况、项目状态、习惯、上周 weekly_review 若有）。
2. create 或 update weekly_review（period_start 为本周一），填写 wins、stalled、to_drop、next_focus。
3. 将明显停滞任务 update 至合适 list_type；reply 结构化呈现成果、阻碍、遗留与下周重点。
""",
        "context": "_context_weekly_review",
    },
    "habits": {
        "label": "帮助我养成习惯",
        "message": "帮助我养成习惯",
        "instruction": """
用户触发了「习惯优化」快捷操作。请：
1. 阅读下方「习惯快照」（活跃习惯、摩擦记录、连续天数）。
2. 在 reply 中标注：保留 / 放弃 / 重新设计 的建议及理由。
3. 可通过 update habit（status、min_version、trigger_desc）或 create habit_friction 记录；必要时 create 1 条新 habit。勿一次改太多。
""",
        "context": "_context_habits",
    },
    "reset_routine": {
        "label": "帮助我重新调整日常",
        "message": "帮助我重新调整日常",
        "instruction": """
用户触发了「日常程序重置」快捷操作。请：
1. 阅读下方「日常程序快照」（morning/shutdown routine、今日/本周计划、个人设置）。
2. 简化或 create/update routine 步骤（type=morning 或 shutdown）；同步 update daily_plan 的 must_win 或 protected_focus。
3. reply 给出可执行的启动与收尾流程，控制在 3–5 步内。
""",
        "context": "_context_reset_routine",
    },
    "remember_preference": {
        "label": "记住这个偏好",
        "message": "我想保存一个偏好到个人设置",
        "instruction": """
用户触发了「保存偏好」快捷操作。请：
1. 若用户尚未说明具体偏好内容，在 reply 中询问 key、value 与 category（energy/work_style/constraints/preferences），本次 operations 为空。
2. 仅当用户在本轮或上一轮已明确说出偏好且可写入时，create/update memory；否则不要猜测写入。
3. 写入前在 reply 中复述将保存的内容并请用户确认；用户已明确请求保存时可一并写入。
4. 对应 Web App 的 memory 表，而非文件系统。
""",
        "context": "_context_remember_preference",
    },
}


def list_quick_queries() -> list[dict[str, str]]:
    return [
        {"id": qid, "label": str(q["label"]), "message": str(q["message"])}
        for qid, q in QUICK_QUERIES.items()
    ]


def get_quick_query(query_id: str | None) -> QuickQueryDef | None:
    if query_id and query_id in QUICK_QUERIES:
        return QUICK_QUERIES[query_id]
    return None


def build_quick_query_context(db: Session, query_id: str) -> str:
    q = get_quick_query(query_id)
    if not q:
        return ""
    builder_name = q.get("context")
    if isinstance(builder_name, str) and builder_name.startswith("_context_"):
        builder = globals().get(builder_name)
        if callable(builder):
            return builder(db)
    return ""


def build_quick_query_instruction(query_id: str) -> str:
    q = get_quick_query(query_id)
    if not q:
        return ""
    instruction = q.get("instruction", "")
    return f"\n# 快捷操作: {q['label']}\n{instruction.strip()}\n"


def _week_start(d: date | None = None) -> date:
    d = d or date.today()
    return d - timedelta(days=d.weekday())


def _context_setup(db: Session) -> str:
    lines = ["## 系统基线快照\n"]
    counts = {
        "goals": db.query(Goal).count(),
        "projects": db.query(Project).count(),
        "tasks": db.query(Task).count(),
        "habits": db.query(Habit).count(),
        "memory": db.query(Memory).count(),
        "daily_plans": db.query(DailyPlan).count(),
        "weekly_plans": db.query(WeeklyPlan).count(),
    }
    for k, v in counts.items():
        lines.append(f"- {k}: {v}")
    lines.append(f"- inbox 未分类: {db.query(InboxItem).filter(InboxItem.triage_status == 'uncategorized').count()}")
    return "\n".join(lines)


def _context_focus(db: Session) -> str:
    today = date.today()
    lines = ["## 专注优先级快照\n"]

    top_goal = db.query(Goal).filter(Goal.status == "active").order_by(Goal.sort_order).first()
    lines.append("### 仪表盘焦点")
    if top_goal:
        lines.append(f"- 首要目标 [{top_goal.id}]: {top_goal.title}")
    else:
        lines.append("- 无活跃目标")

    must_ship = (
        db.query(Task)
        .filter(Task.priority == "must_ship", Task.list_type != "done")
        .order_by(Task.sort_order)
        .limit(5)
        .all()
    )
    lines.append("\n### 必交付任务")
    for t in must_ship:
        lines.append(f"- [{t.id}] {t.title}" + (f" 截止 {t.due_date}" if t.due_date else ""))
    if not must_ship:
        lines.append("- 无")

    commitments = (
        db.query(Commitment)
        .filter(Commitment.status == "pending")
        .order_by(Commitment.deadline.asc().nullslast())
        .limit(5)
        .all()
    )
    lines.append("\n### 待完成承诺")
    for c in commitments:
        lines.append(f"- [{c.id}] {c.content[:60]}" + (f" 截止 {c.deadline}" if c.deadline else ""))
    if not commitments:
        lines.append("- 无")

    daily = db.query(DailyPlan).filter(DailyPlan.date == today).first()
    lines.append("\n### 今日计划")
    if daily:
        lines.append(f"- 必赢: {daily.must_win or '未设置'}")
        lines.append(f"- Top3: {daily.top3 or '未设置'}")
    else:
        lines.append("- 未设置")

    week_start = _week_start(today)
    sessions = (
        db.query(FocusSession)
        .filter(FocusSession.started_at >= datetime.combine(week_start, datetime.min.time()))
        .limit(5)
        .all()
    )
    lines.append("\n### 本周深度工作（最近）")
    for s in sessions:
        lines.append(f"- {s.target or '未命名'}: {s.actual_minutes or 0} 分钟")
    if not sessions:
        lines.append("- 无记录")

    return "\n".join(lines)


def _context_plan_week(db: Session) -> str:
    today = date.today()
    week_start = _week_start(today)
    lines = ["## 周规划快照\n"]

    for g in db.query(Goal).filter(Goal.status == "active").order_by(Goal.sort_order).limit(5):
        lines.append(f"- 目标 [{g.id}]: {g.title}")

    lines.append("")
    for p in db.query(Project).filter(Project.status == "active").limit(5):
        lines.append(f"- 项目 [{p.id}]: {p.title} → {p.next_action or '无 next action'}")

    lines.append("")
    for c in db.query(Commitment).filter(Commitment.status == "pending").limit(5):
        lines.append(f"- 承诺 [{c.id}]: {c.content[:50]}")

    lines.append("")
    for h in db.query(Habit).filter(Habit.status == "active").limit(5):
        lines.append(f"- 习惯 [{h.id}]: {h.name}")

    lines.append("\n### 个人设置（精力/约束）")
    for m in db.query(Memory).filter(Memory.category.in_(["energy", "constraints", "work_style"])).limit(8):
        lines.append(f"- {m.key}: {m.value}")

    weekly = db.query(WeeklyPlan).filter(WeeklyPlan.week_start == week_start).first()
    lines.append(f"\n### 本周计划 (week_start={week_start.isoformat()})")
    if weekly:
        lines.append(f"- outcomes: {weekly.outcomes or '空'}")
        lines.append(f"- protected_time: {weekly.protected_time or '空'}")
    else:
        lines.append("- 尚未创建 weekly_plan")

    return "\n".join(lines)


def _context_overwhelmed(db: Session) -> str:
    lines = ["## 过载分流快照\n"]

    for lst, label in [
        ("next_actions", "下一步行动"),
        ("this_week", "本周任务"),
        ("waiting", "等待中"),
    ]:
        tasks = db.query(Task).filter(Task.list_type == lst).order_by(Task.sort_order).limit(10).all()
        lines.append(f"\n### {label} ({len(tasks)} 条展示)")
        for t in tasks:
            lines.append(f"- [{t.id}] {t.title} ({t.priority or '无优先级'})")

    lines.append("\n### 待完成承诺")
    for c in db.query(Commitment).filter(Commitment.status == "pending").limit(8):
        lines.append(f"- [{c.id}] {c.content[:50]}")

    inbox_count = db.query(InboxItem).filter(InboxItem.triage_status == "uncategorized").count()
    lines.append(f"\n### 收件箱未分类: {inbox_count} 条")
    for item in db.query(InboxItem).filter(InboxItem.triage_status == "uncategorized").limit(5):
        lines.append(f"- [{item.id}] {item.raw_content[:60]}")

    return "\n".join(lines)


def _context_goal_to_plan(db: Session) -> str:
    lines = ["## 目标转计划快照\n"]
    goals = db.query(Goal).filter(Goal.status == "active").order_by(Goal.sort_order).limit(5).all()
    for g in goals:
        proj_count = db.query(Project).filter(Project.goal_id == g.id).count()
        task_count = db.query(Task).filter(Task.goal_id == g.id, Task.list_type != "done").count()
        lines.append(
            f"- 目标 [{g.id}] {g.title} | 里程碑: {g.current_milestone or '无'} | "
            f"关联项目: {proj_count} | 未完成任务: {task_count}"
        )
    if not goals:
        lines.append("- 无活跃目标，需先 create goal 或请用户指定")
    return "\n".join(lines)


def _context_weekly_review(db: Session) -> str:
    week_start = _week_start()
    lines = [f"## 周回顾快照 (week_start={week_start.isoformat()})\n"]

    week_tasks = db.query(Task).filter(Task.list_type == "this_week").all()
    done = sum(1 for t in week_tasks if t.completed_at or t.list_type == "done")
    lines.append(f"- 本周任务: 共 {len(week_tasks)}，已完成 {done}")

    for p in db.query(Project).filter(Project.status == "active").limit(5):
        lines.append(f"- 项目 [{p.id}] {p.title}: next={p.next_action or '无'}")

    for h in db.query(Habit).filter(Habit.status == "active").limit(5):
        lines.append(f"- 习惯 [{h.id}] {h.name}: 连续 {h.current_streak} 天")

    prev = (
        db.query(WeeklyReview)
        .filter(WeeklyReview.period_start < week_start)
        .order_by(WeeklyReview.period_start.desc())
        .first()
    )
    if prev:
        lines.append(f"\n### 上次回顾 ({prev.period_start})")
        lines.append(f"- wins: {prev.wins or '无'}")
        lines.append(f"- next_focus: {prev.next_focus or '无'}")

    return "\n".join(lines)


def _context_habits(db: Session) -> str:
    lines = ["## 习惯快照\n"]
    for h in db.query(Habit).all():
        lines.append(
            f"- [{h.id}] {h.name} | status={h.status} | 连续 {h.current_streak} 天 | "
            f"最小版本: {h.min_version or '无'}"
        )
    frictions = db.query(HabitFriction).order_by(HabitFriction.id.desc()).limit(8).all()
    lines.append("\n### 摩擦记录")
    for f in frictions:
        lines.append(f"- habit_id={f.habit_id}: {f.description or '无描述'}")
    if not frictions:
        lines.append("- 无")
    return "\n".join(lines)


def _context_reset_routine(db: Session) -> str:
    today = date.today()
    lines = ["## 日常程序快照\n"]
    for r in db.query(Routine).filter(Routine.is_active == True).order_by(Routine.type, Routine.step_order):  # noqa: E712
        lines.append(f"- [{r.id}] {r.type} 步骤{r.step_order}: {r.content or '空'}")
    if not db.query(Routine).filter(Routine.is_active == True).count():  # noqa: E712
        lines.append("- 无活跃 routine")

    daily = db.query(DailyPlan).filter(DailyPlan.date == today).first()
    lines.append("\n### 今日计划")
    if daily:
        lines.append(f"- must_win: {daily.must_win or '无'}")
        lines.append(f"- protected_focus: {daily.protected_focus or '无'}")
    else:
        lines.append("- 未设置")

    lines.append("\n### 个人设置")
    for m in db.query(Memory).limit(8):
        lines.append(f"- {m.key}: {m.value}")

    return "\n".join(lines)


def _context_remember_preference(db: Session) -> str:
    lines = ["## 已有个人设置\n"]
    for m in db.query(Memory).order_by(Memory.updated_at.desc()).limit(15):
        lines.append(f"- [{m.id}] {m.key} ({m.category or '无分类'}): {m.value}")
    if not db.query(Memory).count():
        lines.append("- 尚无 memory 记录")
    return "\n".join(lines)
