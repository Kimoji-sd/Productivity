r"""
一次性 AI 对话集成测试脚本 — 可随时整文件删除。

用法（在 backend 目录，后端已启动）:
    .\.venv\Scripts\python scripts\_disposable_ai_chat_test.py
    .\.venv\Scripts\python scripts\_disposable_ai_chat_test.py --base-url http://127.0.0.1:8000
    .\.venv\Scripts\python scripts\_disposable_ai_chat_test.py --start-from 1-16

报告输出: scripts/_ai_chat_test_report.json
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import httpx

FAILURE_MARKERS = (
    "数据写入失败",
    "正在处理中，请稍后重试",
    "抱歉，我无法处理这个请求",
    "LLM 未配置",
    "AI 服务请求失败",
)

REPORT_PATH = Path(__file__).resolve().parent / "_ai_chat_test_report.json"
RETRY_REPORT_PATH = Path(__file__).resolve().parent / "_ai_chat_retry_report.json"


@dataclass
class TestCase:
    id: str
    phase: str
    label: str
    message: str
    expect_modules: list[str] = field(default_factory=list)
    expect_modules_one_of: list[str] = field(default_factory=list)
    expect_any_module: bool = False
    allow_no_modules: bool = False
    expect_write_failure: bool = False
    auto_confirm_deletes: bool = False


TEST_CASES: list[TestCase] = [
    # ── 阶段一：创建 ──
    TestCase("1-01", "1-create", "个人设置 / memory", "帮我记住我的工作偏好：我每天早上 8:30 起床，晚上 1 点睡，晚上 8 点到 11 点精力最好，上班时间是 9 点到 18 点。请写入个人设置。", expect_modules=["memory"]),
    TestCase("1-02", "1-create", "捕获收件箱 / inbox_item", "我刚想到几件事还没分类：要给房东发微信问维修进度、研究一下明年考 PMP 值不值、周末想买一台空气炸锅。先帮我丢进收件箱，别急着拆任务。", expect_modules=["inbox"]),
    TestCase("1-03", "1-create", "目标·活跃 / goal", "我想认真推进一个目标：今年年底前把体脂降到 18%。这对我自信和体检指标都很重要。请创建为活跃目标，截止日设在 2026-12-31。", expect_modules=["goals"]),
    TestCase("1-04", "1-create", "目标·暂缓 / goal", "还有一个方向我暂时不承诺：学西班牙语到能日常对话。先放到暂缓目标里，别拆项目。", expect_modules_one_of=["goals", "someday"]),
    TestCase("1-05", "1-create", "项目·进行中 / project", "围绕「降体脂」这个目标，帮我建一个进行中的项目：三个月饮食与训练计划。下一步行动是「今晚列出本周三餐模板」。", expect_modules=["projects"]),
    TestCase("1-06", "1-create", "项目·等待中 / project", "还有一个项目卡住了：等公司 HR 批复居家办公申请。帮我建成等待中项目，写清楚在等 HR 邮件，跟进日期设到 2026-06-23。", expect_modules=["projects"]),
    TestCase("1-07", "1-create", "任务·下一步 / task", "给「三个月饮食与训练计划」这个项目加三条下一步行动：①买厨房秤 ②预约体测 ③整理现有健身装备。都要具体、今天就能开始做。", expect_modules=["tasks"]),
    TestCase("1-08", "1-create", "任务·本周 / task", "这周我必须交付：完成 Q2 复盘初稿（高优先级）、约牙医洗牙、还图书馆的书。放进本周任务，复盘那条标成 must_ship。", expect_modules=["tasks"]),
    TestCase("1-09", "1-create", "任务·等待他人 / task", "有件事在等同事：等小王把销售数据 Excel 发我，我才能做月报图表。帮我记成等待他人的任务。", expect_modules=["tasks"]),
    TestCase("1-10", "1-create", "习惯 / habit", "我想养成两个习惯：①工作日 19:00–20:00 健身（最少版：15 分钟拉伸也算）②每晚 11:30 前关屏幕。写清触发条件和最小版本。", expect_modules=["habits"]),
    TestCase("1-11", "1-create", "习惯打卡 / habit_log", "今天健身和关屏幕两个习惯我都完成了，帮我把今天（2026-06-16）打卡记上。", expect_modules=["habits"]),
    TestCase("1-12", "1-create", "习惯摩擦 / habit_friction", "昨晚健身习惯失败了：加班到 9 点半太累直接躺平。帮我记一条摩擦到习惯摩擦记录里，对策是「把健身最早开始时间改到 18:30，加班日只做 10 分钟最小版」。", expect_modules=["habits"]),
    TestCase("1-13", "1-create", "规划·每日 / daily_plan", "帮我制定今天的日计划：今日必赢是「完成 Q2 复盘初稿」；Top3 是写复盘、健身 1 小时、处理收件箱 15 分钟；下午 2–4 点是保护专注时间。", expect_modules=["planning"]),
    TestCase("1-14", "1-create", "规划·每周 / weekly_plan", "这是本周（从 2026-06-16 这周一开始）的周计划：成果是完成 Q2 复盘、健身 4 次、收件箱清零；周三晚和周六上午是保护时间；约束是周三全天会议很多。", expect_modules=["planning"]),
    TestCase("1-15", "1-create", "规划·专注块 / focus_block", "根据我晚上精力最好，帮我在本周计划里加两个专注块：周二和周四 20:00–21:30 写复盘，每次结束后散步 10 分钟恢复。", expect_modules=["planning"]),
    TestCase("1-16", "1-create", "回顾·每周 / weekly_review", "帮我起草本周回顾（周期从 2026-06-16 开始）：本周赢点是复盘框架搭好了；卡住的是居家办公审批；要放弃的是追完美排版；下周重点是交复盘终稿。", expect_modules=["reviews"]),
    TestCase("1-17", "1-create", "回顾·每月 / monthly_review", "再帮我写 6 月份月度回顾：赢点是建立了健身习惯；模式是我一加班就跳过运动；下月要改变的是设定加班日最小健身版本。", expect_modules=["reviews"]),
    TestCase("1-18", "1-create", "承诺·对他人 / commitment", "我答应过产品经理：周五前把用户调研结论发给她。帮我记成对他的承诺，截止 2026-06-20，状态待完成。", expect_modules=["commitments"]),
    TestCase("1-19", "1-create", "承诺·已委托 / commitment", "我把设计稿配色交给实习生小李做了，约定周三检查进度。帮我记成已委托事项，检查日是 2026-06-18。", expect_modules=["commitments"]),
    TestCase("1-20", "1-create", "专注·深度工作 / focus_session", "刚才我做了 90 分钟深度工作，目标是写 Q2 复盘的数据部分，实际专注了 75 分钟，结果是比较完整地写完了用户增长章节。", expect_modules=["focus"]),
    TestCase("1-21", "1-create", "专注·干扰 / distraction", "下午写复盘时被微信消息打断了 3 次，模式是一看到红点就想回。对策是专注时段手机放客厅。帮我记下来。", expect_modules=["focus"]),
    TestCase("1-22", "1-create", "日常程序·早晨 / routine", "帮我设计一个早晨启动程序，大概 5 步：喝水、看今日计划、处理收件箱 15 分钟、确认今日必赢、开始第一项深度工作。按顺序写好。", expect_modules=["routines"]),
    TestCase("1-23", "1-create", "日常程序·关机 / routine", "再帮我写下班关机仪式：收尾邮件、更新明日 Top3、清空收件箱、记录一个牵挂事项、关电脑。按顺序创建。", expect_modules=["routines"]),
    TestCase("1-24", "1-create", "暂存想法 / someday_idea", "有几个以后可能做的想法先存着：学潜水、写一本效率小册子、和朋友合伙开咖啡馆。分类随便标 idea 就行。", expect_modules=["someday"]),
    # ── 阶段二：更新 ──
    TestCase("2-01", "2-update", "目标升级", "把「学西班牙语到能日常对话」这个目标升级成活跃目标，并加一句当前里程碑：先完成 30 天 Duolingo 打卡。", expect_modules=["goals"]),
    TestCase("2-02", "2-update", "项目状态流转", "「等公司 HR 批复居家办公申请」这个项目有进展了，HR 已口头同意，帮我把状态改回进行中，下一步行动改成「周五前补交书面申请」。", expect_modules=["projects"]),
    TestCase("2-03", "2-update", "任务完成", "「完成 Q2 复盘初稿」这条本周任务我已经做完了，帮我标记完成并移到已完成。", expect_modules=["tasks"]),
    TestCase("2-04", "2-update", "任务解阻塞", "「等小王把销售数据 Excel 发我」小王已经发了，帮我把这条任务移回下一步行动，标题改成「用销售数据做月报图表」。", expect_modules=["tasks"]),
    TestCase("2-05", "2-update", "习惯调整", "把「工作日健身」这个习惯的触发条件改成「吃完晚饭立刻换衣服」，最小版本改成「10 分钟弹力带」。", expect_modules=["habits"]),
    TestCase("2-06", "2-update", "日计划完成", "更新今天的日计划：今日必赢已经完成了，帮我把 is_completed 标成 true。", expect_modules=["planning"]),
    TestCase("2-07", "2-update", "承诺完成", "我对产品经理的承诺「周五前发调研结论」已经完成了，状态改成 fulfilled。", expect_modules=["commitments"]),
    # ── 阶段三：跨板块 ──
    TestCase("3-01", "3-composite", "低能量减负", "我今天能量很低，下午还被会议占满了。帮我根据现状减负：保留一个今日必赢，把非紧急任务从本周挪回下一步行动，并更新今日计划。不要创建空项目。", expect_any_module=True),
    TestCase("3-02", "3-composite", "收件箱分流", "帮我分流收件箱：问房东维修的建成等待他人的任务；考 PMP 的放进暂存想法；空气炸锅那条如果不需要行动就删掉或归档到 someday。", expect_any_module=True, auto_confirm_deletes=True),
    TestCase("3-03", "3-composite", "仪表盘 must_ship", "按我现在的目标和本周计划，帮我在仪表盘上会显示的 must_ship 任务补齐——如果缺的话创建 1–2 条具体任务，别写空标题。", expect_modules=["tasks"]),
    # ── 阶段四：场景 ──
    TestCase("4-01", "4-scenario", "注意力/ADHD", "我注意力很差，一坐下来就想刷手机，帮我设计一个能真正开始的任务启动方案，并加一条今天就能做的小任务。", expect_any_module=True),
    TestCase("4-02", "4-scenario", "倦怠", "最近特别累，感觉倦怠了，本周任务太多，帮我砍掉一半只留最重要的。", expect_any_module=True),
    TestCase("4-03", "4-scenario", "习惯场景", "我想养成阅读习惯但总是三天打鱼，用习惯养成的思路帮我重设计这个习惯并写入系统。", expect_modules=["habits"]),
    TestCase("4-04", "4-scenario", "远程办公", "我在家远程办公容易工作和休息混在一起，帮我调整今日计划和关机程序。", expect_any_module=True),
    TestCase("4-05", "4-scenario", "内疚", "今天计划没完成，我很自责。帮我做一次不内耗的复盘，并调整明天计划。", expect_any_module=True),
    TestCase("4-06", "4-scenario", "团队管理", "我管 5 个人，下周要交团队 OKR，帮我建项目和本周任务清单。", expect_any_module=True),
    # ── 阶段五：删除与边界 ──
    TestCase("5-01", "5-delete", "删除暂存想法", "「空气炸锅」那条暂存想法我不想要了，帮我删掉。", expect_any_module=True, auto_confirm_deletes=True),
    TestCase("5-02", "5-delete", "删除指定项", "把「学潜水」那条暂存想法删掉，其他不动。", expect_any_module=True, auto_confirm_deletes=True),
    TestCase("5-03", "5-negative", "空项目校验", "帮我创建一个项目但不用写标题。", expect_write_failure=True, allow_no_modules=True),
]


@dataclass
class TestResult:
    id: str
    phase: str
    label: str
    passed: bool
    elapsed_sec: float
    updated_modules: list[str]
    pending_deletes: int
    reply_preview: str
    reason: str = ""


def _has_failure_reply(reply: str) -> str | None:
    for marker in FAILURE_MARKERS:
        if marker in reply:
            return marker
    return None


def _evaluate(case: TestCase, body: dict[str, Any]) -> tuple[bool, str]:
    reply = body.get("reply", "")
    modules = body.get("updated_modules") or []
    pending = body.get("pending_deletes") or []

    if case.expect_write_failure:
        if "数据写入失败" in reply or (not modules and not pending):
            return True, "按预期：写入被拒绝或无有效操作"
        return False, "负向用例未触发预期失败"

    marker = _has_failure_reply(reply)
    if marker:
        return False, f"回复含失败标记: {marker}"

    if case.expect_modules_one_of:
        if not any(m in modules for m in case.expect_modules_one_of) and not pending:
            return False, f"未命中任一预期模块 {case.expect_modules_one_of}，实际 {modules}"

    if case.expect_modules:
        missing = [m for m in case.expect_modules if m not in modules]
        if missing and not pending:
            return False, f"缺少预期模块 {missing}，实际 {modules}"

    if case.expect_any_module and not modules and not pending:
        return False, f"预期至少更新一个模块，实际 {modules}"

    if not case.allow_no_modules and not case.expect_modules and not case.expect_any_module:
        if not modules and not pending:
            return False, "无模块更新且无待确认删除"

    return True, "OK"


def run_case(client: httpx.Client, base_url: str, case: TestCase) -> TestResult:
    started = time.perf_counter()
    try:
        resp = client.post(
            f"{base_url}/api/chat",
            json={"message": case.message, "history": []},
        )
        elapsed = time.perf_counter() - started

        if resp.status_code != 200:
            return TestResult(
                case.id, case.phase, case.label, False, elapsed, [], 0, "",
                reason=f"HTTP {resp.status_code}: {resp.text[:200]}",
            )

        body = resp.json()
        if case.auto_confirm_deletes and body.get("pending_deletes"):
            del_resp = client.post(
                f"{base_url}/api/chat/confirm-deletes",
                json={"operations": body["pending_deletes"]},
            )
            if del_resp.status_code != 200:
                return TestResult(
                    case.id, case.phase, case.label, False, elapsed,
                    body.get("updated_modules", []), len(body["pending_deletes"]),
                    body.get("reply", "")[:120],
                    reason=f"确认删除失败 HTTP {del_resp.status_code}",
                )
            body["updated_modules"] = sorted(
                set(body.get("updated_modules", [])) | set(del_resp.json().get("updated_modules", []))
            )

        passed, reason = _evaluate(case, body)
        return TestResult(
            case.id, case.phase, case.label, passed, elapsed,
            body.get("updated_modules", []),
            len(body.get("pending_deletes") or []),
            body.get("reply", "")[:160],
            reason=reason,
        )
    except httpx.TimeoutException:
        elapsed = time.perf_counter() - started
        return TestResult(case.id, case.phase, case.label, False, elapsed, [], 0, "", reason="HTTP 客户端超时")
    except httpx.HTTPError as exc:
        elapsed = time.perf_counter() - started
        return TestResult(case.id, case.phase, case.label, False, elapsed, [], 0, "", reason=str(exc))


def safe_print(text: str) -> None:
    encoding = getattr(sys.stdout, "encoding", None) or "utf-8"
    sys.stdout.buffer.write((text + "\n").encode(encoding, errors="replace"))
    sys.stdout.flush()


def write_report(report: dict[str, Any], path: Path = REPORT_PATH) -> None:
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="AI 对话 API 集成测试（可删除脚本）")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000")
    parser.add_argument("--timeout", type=float, default=150.0, help="单条请求超时秒数")
    parser.add_argument("--start-from", default="", help="从指定用例 id 继续，如 1-16")
    parser.add_argument("--only", default="", help="只跑指定用例，逗号分隔，如 1-02,3-03")
    args = parser.parse_args()

    safe_print(f"目标: {args.base_url}")
    cases = TEST_CASES
    if args.only:
        only_ids = {x.strip() for x in args.only.split(",") if x.strip()}
        cases = [c for c in TEST_CASES if c.id in only_ids]
        safe_print(f"仅运行: {', '.join(c.id for c in cases)}")
    elif args.start_from:
        cases = [c for c in TEST_CASES if c.id >= args.start_from]
        safe_print(f"从 {args.start_from} 继续，剩余 {len(cases)} 条")
    safe_print(f"用例数: {len(cases)}")
    safe_print("-" * 60)

    timeout = httpx.Timeout(args.timeout, connect=10.0)
    results: list[TestResult] = []

    if not cases:
        safe_print("没有匹配的用例")
        return 1

    try:
        with httpx.Client(timeout=timeout) as client:
            try:
                ping = client.get(f"{args.base_url}/api/dashboard")
                if ping.status_code != 200:
                    safe_print(f"后端不可用: HTTP {ping.status_code}")
                    return 1
            except httpx.HTTPError as exc:
                safe_print(f"无法连接后端: {exc}")
                return 1

            for i, case in enumerate(cases, 1):
                safe_print(f"[{i}/{len(cases)}] {case.id} {case.label} ...", )
                result = run_case(client, args.base_url, case)
                results.append(result)
                status = "PASS" if result.passed else "FAIL"
                safe_print(f"    -> {status} ({result.elapsed_sec:.1f}s) {result.reason}")
                if not result.passed:
                    safe_print(f"       回复: {result.reply_preview}")
    finally:
        passed = sum(1 for r in results if r.passed)
        failed = len(results) - passed
        total_sec = sum(r.elapsed_sec for r in results)
        report = {
            "run_at": datetime.now().isoformat(timespec="seconds"),
            "base_url": args.base_url,
            "total": len(results),
            "passed": passed,
            "failed": failed,
            "total_elapsed_sec": round(total_sec, 1),
            "results": [asdict(r) for r in results],
        }
        if results:
            out = RETRY_REPORT_PATH if args.only else REPORT_PATH
            write_report(report, out)

    passed = sum(1 for r in results if r.passed)
    failed = len(results) - passed
    total_sec = sum(r.elapsed_sec for r in results)

    safe_print("=" * 60)
    safe_print(f"完成: {passed} 通过 / {failed} 失败 / 共 {len(results)} 条 / 耗时 {total_sec/60:.1f} 分钟")
    out = RETRY_REPORT_PATH if args.only else REPORT_PATH
    safe_print(f"报告: {out}")
    if failed:
        safe_print("\n失败用例:")
        for r in results:
            if not r.passed:
                safe_print(f"  - {r.id} [{r.label}] {r.reason}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
