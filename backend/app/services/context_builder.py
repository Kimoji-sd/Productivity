"""Build system prompt and SQLite context summary for AI chat."""

from datetime import date, timedelta
from pathlib import Path

from sqlalchemy.orm import Session

from app.models.all_models import Commitment, DailyPlan, Goal, Habit, InboxItem, Memory, Project, SomedayIdea, Task, WeeklyPlan
from app.services.quick_queries import build_quick_query_context, build_quick_query_instruction

PROMPTS_DIR = Path(__file__).resolve().parent.parent / "prompts"

SITUATION_KEYWORDS = {
    "adhd.md": ["注意力", "分心", "集中", "ADHD", "专注"],
    "burnout.md": ["累", "疲惫", "没力气", "倦怠", " burnout"],
    "creative.md": ["创意", "设计", "灵感"],
    "entrepreneur.md": ["创业", "startup", "公司"],
    "executive.md": ["高管", "会议", "决策"],
    "freelancer.md": ["自由职业", "接单", "freelance"],
    "guilt.md": ["内疚", "自责", "没做好"],
    "habits.md": ["习惯", "坚持", "打卡"],
    "manager.md": ["管理", "团队", "下属"],
    "parent.md": ["孩子", "带娃", "父母"],
    "remote.md": ["远程", "在家工作", "居家"],
    "student.md": ["学生", "考试", "论文"],
}

SITUATION_LABELS = {
    "adhd.md": "注意力 / ADHD",
    "burnout.md": "倦怠恢复",
    "creative.md": "创意工作者",
    "entrepreneur.md": "创业者",
    "executive.md": "高管",
    "freelancer.md": "自由职业",
    "guilt.md": "内疚与恢复",
    "habits.md": "习惯养成",
    "manager.md": "团队管理",
    "parent.md": "为人父母",
    "remote.md": "远程办公",
    "student.md": "学生",
}

OPERATION_SCHEMA = """
你必须以 JSON 格式回复，结构如下：
{
  "reply": "给用户看的自然语言回复",
  "operations": [
    {
      "action": "create | update | delete | query",
      "target_table": "goal | project | task | habit | habit_log | commitment | daily_plan | weekly_plan | focus_block | focus_session | distraction | weekly_review | monthly_review | routine | inbox_item | someday_idea | memory",
      "data": { "field": "value" },
      "condition": { "id": 123 }
    }
  ],
  "diagnosis": {
    "bottleneck": "priorities | overload | unclear_actions | bad_estimates | weak_boundaries | low_energy | null",
    "framework_used": "energy_management | task_initiation | time_blocking | boundary_scripts | weekly_review | shutdown_ritual | capture_system | null",
    "traps_avoided": ["generic_advice"]
  }
}
约束：operations 最多 10 条；delete 需谨慎；日期用 YYYY-MM-DD（或 today/今天/今日）；只输出合法 JSON，不要 markdown 代码块。
create 必填字段：goal/project/task 需 title；habit 需 name；commitment 需 content；daily_plan 需 date（可省略则默认今天）；weekly_plan 需 week_start（可省略则默认本周一）；routine 需 type；memory 仅用于 key-value 偏好；inbox_item 用 raw_content（可用 content 字段，多条请拆成多条 create）；someday_idea 用 content（多条请拆成多条 create 或传 items 数组）。
等待他人输入的事项必须写入 task 表且 list_type=waiting、填写 waiting_on，不要写入 commitment。
update/delete：优先用上下文中方括号里的 condition.id（如 [12]）；若无 id，在 condition 中提供 title/name/content/date 等可识别字段。
daily_plan / weekly_plan / weekly_review / monthly_review / habit_log 若记录已存在，create 会自动转为更新。
制定作息/计划时优先写入 daily_plan、habit、routine、memory，不要随意 create 空的 project。
"""


def _read_prompt_file(path: Path) -> str:
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


def match_situations(message: str) -> list[str]:
    matched = []
    for filename, keywords in SITUATION_KEYWORDS.items():
        if any(kw.lower() in message.lower() for kw in keywords):
            matched.append(filename)
    return matched


def list_situations() -> list[dict[str, str]]:
    return [
        {"id": filename, "label": SITUATION_LABELS.get(filename, filename)}
        for filename in SITUATION_KEYWORDS
    ]


def resolve_situation_files(user_message: str, situation: str | None = None) -> list[str]:
    if situation and situation in SITUATION_KEYWORDS:
        return [situation]
    return match_situations(user_message)


def build_data_context(db: Session) -> str:
    lines = ["## 当前数据上下文\n"]

    memories = db.query(Memory).limit(10).all()
    if memories:
        lines.append("### 个人设置")
        for m in memories:
            lines.append(f"- {m.key}: {m.value}")

    goals = db.query(Goal).filter(Goal.status == "active").order_by(Goal.sort_order).limit(5).all()
    lines.append("\n### 活跃目标")
    for g in goals:
        lines.append(f"- [{g.id}] {g.title}" + (f" (截止 {g.deadline})" if g.deadline else ""))

    projects = db.query(Project).filter(Project.status == "active").limit(5).all()
    lines.append("\n### 进行中项目")
    for p in projects:
        lines.append(f"- [{p.id}] {p.title}" + (f" → {p.next_action}" if p.next_action else ""))

    waiting_projects = db.query(Project).filter(Project.status == "waiting").limit(5).all()
    if waiting_projects:
        lines.append("\n### 等待中项目")
        for p in waiting_projects:
            extra = f" (等: {p.waiting_on})" if p.waiting_on else ""
            lines.append(f"- [{p.id}] {p.title}{extra}")

    tasks = db.query(Task).filter(Task.list_type == "this_week").limit(8).all()
    lines.append("\n### 本周任务")
    for t in tasks:
        lines.append(f"- [{t.id}] {t.title} ({t.priority or '无优先级'})")

    waiting_tasks = db.query(Task).filter(Task.list_type == "waiting").limit(8).all()
    if waiting_tasks:
        lines.append("\n### 等待他人任务")
        for t in waiting_tasks:
            extra = f" (等: {t.waiting_on})" if t.waiting_on else ""
            lines.append(f"- [{t.id}] {t.title}{extra}")

    done_tasks = db.query(Task).filter(Task.list_type == "done").order_by(Task.updated_at.desc()).limit(5).all()
    if done_tasks:
        lines.append("\n### 最近完成任务")
        for t in done_tasks:
            lines.append(f"- [{t.id}] {t.title}")

    commitments = db.query(Commitment).filter(Commitment.status != "fulfilled").limit(8).all()
    if commitments:
        lines.append("\n### 未完成承诺")
        for c in commitments:
            who = f" → {c.target_person}" if c.target_person else ""
            lines.append(f"- [{c.id}] {c.content}{who} ({c.status})")

    inbox_items = (
        db.query(InboxItem)
        .filter(InboxItem.triage_status.in_(("uncategorized", "pending", None)))
        .order_by(InboxItem.id.desc())
        .limit(10)
        .all()
    )
    if inbox_items:
        lines.append("\n### 收件箱（未分类）")
        for item in inbox_items:
            preview = (item.raw_content or "")[:60]
            lines.append(f"- [{item.id}] {preview}")

    someday_items = db.query(SomedayIdea).order_by(SomedayIdea.id.desc()).limit(10).all()
    if someday_items:
        lines.append("\n### 暂存想法")
        for idea in someday_items:
            preview = (idea.content or "")[:60]
            lines.append(f"- [{idea.id}] {preview}")

    habits = db.query(Habit).filter(Habit.status == "active").limit(5).all()
    lines.append("\n### 活跃习惯")
    for h in habits:
        lines.append(f"- [{h.id}] {h.name} (连续 {h.current_streak} 天)")

    today = date.today()
    daily = db.query(DailyPlan).filter(DailyPlan.date == today).first()
    week_start = today - timedelta(days=today.weekday())
    weekly = db.query(WeeklyPlan).filter(WeeklyPlan.week_start == week_start).first()

    lines.append("\n### 今日/本周计划")
    if daily:
        lines.append(f"- [{daily.id}] 今日计划 ({daily.date}): 必赢={daily.must_win or '未设置'}")
    else:
        lines.append("- 今日计划: 未设置")
    if weekly:
        lines.append(f"- 本周成果: {weekly.outcomes or '未设置'}")
    else:
        lines.append("- 本周计划: 未设置")

    return "\n".join(lines)


def build_system_prompt(
    db: Session,
    user_message: str,
    situation: str | None = None,
    quick_query: str | None = None,
) -> str:
    parts = []

    skill = _read_prompt_file(PROMPTS_DIR / "SKILL.md")
    frameworks = _read_prompt_file(PROMPTS_DIR / "frameworks.md")
    traps = _read_prompt_file(PROMPTS_DIR / "traps.md")

    parts.append("# 角色与路由规则\n" + skill)
    parts.append("\n# 方法论知识库\n" + frameworks)
    parts.append("\n# 反模式陷阱\n" + traps)

    for filename in resolve_situation_files(user_message, situation):
        content = _read_prompt_file(PROMPTS_DIR / "situations" / filename)
        if content:
            parts.append(f"\n# 场景适配: {filename}\n" + content)

    if quick_query:
        instruction = build_quick_query_instruction(quick_query)
        if instruction:
            parts.append(instruction)
        extra = build_quick_query_context(db, quick_query)
        if extra:
            parts.append("\n" + extra)

    parts.append("\n" + build_data_context(db))
    parts.append("\n# 操作指令 Schema\n" + OPERATION_SCHEMA)

    return "\n".join(parts)
