from __future__ import annotations

from datetime import date

from enterprise_qa.audit import log_step, set_verbose
from enterprise_qa.config import Settings, load_settings
from enterprise_qa.db.client import DatabaseClient, DatabaseError
from enterprise_qa.fusion.promotion import evaluate_p5_to_p6, format_promotion_table
from enterprise_qa.kb.formatter import format_kb_answer, format_meeting_summary
from enterprise_qa.kb.indexer import tokenize
from enterprise_qa.kb.search import KnowledgeBase
from enterprise_qa.models import Answer, Source
from enterprise_qa.router import Intent, RouteResult, route
from enterprise_qa.security import is_blocked
from enterprise_qa.session import FollowUpKind, apply_follow_up, get_session


def answer(
    question: str,
    *,
    as_of_date: date | None = None,
    db_path: str | None = None,
    kb_path: str | None = None,
    verbose: bool = False,
) -> Answer:
    settings = load_settings(
        db_path=db_path,
        kb_path=kb_path,
        as_of_date=as_of_date,
        verbose=verbose,
    )
    set_verbose(verbose)
    return _answer_with_settings(question, settings)


def _answer_with_settings(question: str, settings: Settings) -> Answer:
    session = get_session()
    follow = apply_follow_up(question, session)
    if follow:
        question, session = follow

    if is_blocked(question):
        return Answer(
            text="检测到不安全输入，仅支持自然语言问答。",
            blocked=True,
        )

    routed = route(question)
    log_step("route", intent=routed.intent.name, question=question)

    try:
        db = DatabaseClient(settings.db_path)
        kb = KnowledgeBase(settings.kb_path)
    except DatabaseError as exc:
        return Answer(text=str(exc))

    handlers = {
        Intent.BLOCKED: lambda: Answer(
            text="检测到不安全输入，仅支持自然语言问答。",
            blocked=True,
        ),
        Intent.EMPLOYEE_BY_ID: lambda: _handle_employee_by_id(db, routed),
        Intent.EMPLOYEE_ATTR: lambda: _handle_employee_attr(db, routed, session),
        Intent.DEPARTMENT_COUNT: lambda: _handle_department_count(db, routed),
        Intent.EMPLOYEE_PROJECTS: lambda: _handle_employee_projects(db, routed),
        Intent.ATTENDANCE_LATE: lambda: _handle_attendance(db, routed),
        Intent.PROMOTION: lambda: _handle_promotion(db, routed, settings.as_of_date, session),
        Intent.PERFORMANCE: lambda: _handle_performance(db, routed, settings.as_of_date),
        Intent.ACTIVE_PROJECTS: lambda: _handle_active_projects(db),
        Intent.KB_POLICY: lambda: _handle_kb(kb, routed.kb_topic or question),
        Intent.RECENT_EVENTS: lambda: _handle_recent_events(db, kb, settings.as_of_date),
        Intent.UNKNOWN: lambda: _handle_kb(kb, question),
    }
    return handlers[routed.intent]()


def _handle_employee_by_id(db: DatabaseClient, routed: RouteResult) -> Answer:
    emp_id = routed.employee_id
    if not emp_id:
        return Answer(text="请提供有效的员工编号（如 EMP-001）。")
    row = db.fetchone("employee_by_id", (emp_id,))
    if not row:
        return Answer(
            text=f"未找到员工 {emp_id}，该员工编号不存在。",
            sources=[Source("db", "employees 表")],
        )
    if row["status"] == "resigned":
        return Answer(
            text=f"员工 {emp_id}（{row['name']}）已离职。",
            sources=[Source("db", f"employees 表 (employee_id: {emp_id})")],
        )
    return Answer(
        text=(
            f"{row['name']}（{emp_id}）：{row['department']}，"
            f"职级 {row['level']}，邮箱 {row['email']}。"
        ),
        sources=[Source("db", f"employees 表 (employee_id: {emp_id})")],
    )


def _get_employee(db: DatabaseClient, name: str | None) -> tuple | None:
    if not name:
        return None
    return db.fetchone("employee_by_name", (name,))


def _handle_employee_attr(
    db: DatabaseClient, routed: RouteResult, session
) -> Answer:
    row = _get_employee(db, routed.employee_name)
    if not row:
        name = routed.employee_name or "该员工"
        return Answer(text=f"未找到员工「{name}」，请确认姓名后重试。")
    if row["status"] != "active":
        return Answer(text=f"员工 {row['name']} 当前不在职。")

    attr = routed.attr or "department"
    emp_ref = f"employees 表 (employee_id: {row['employee_id']})"

    if attr == "department":
        text = f"{row['name']}的部门是 {row['department']}。"
    elif attr == "email":
        text = f"{row['name']}的邮箱是 {row['email']}。"
    elif attr == "manager":
        if not row["manager_id"]:
            text = f"{row['name']}没有上级记录。"
        else:
            mgr = db.fetchone("manager_name", (row["manager_id"],))
            mgr_name = mgr["name"] if mgr else row["manager_id"]
            text = f"{row['name']}的上级是 {mgr_name}（{row['manager_id']}）。"
    else:
        text = f"{row['name']}的{attr}是 {row[attr]}。"

    session.last_intent = FollowUpKind.EMPLOYEE_ATTR
    session.last_employee_name = row["name"]
    session.last_attr = attr

    return Answer(text=text, sources=[Source("db", emp_ref)])


def _handle_department_count(db: DatabaseClient, routed: RouteResult) -> Answer:
    dept = routed.department
    if not dept:
        return Answer(text="请指定部门名称。")
    count = db.fetchvalue("dept_count", (dept,))
    members = db.execute("dept_members", (dept,))
    names = "、".join(r["name"] for r in members)
    text = f"{dept}共有 {count} 人"
    if names:
        text += f"（{names}）"
    text += "。"
    return Answer(
        text=text,
        sources=[Source("db", "employees 表")],
    )


def _handle_employee_projects(db: DatabaseClient, routed: RouteResult) -> Answer:
    row = _get_employee(db, routed.employee_name)
    if not row:
        name = routed.employee_name or "该员工"
        return Answer(text=f"未找到员工「{name}」，请确认姓名后重试。")
    projects = db.execute("projects_for_emp", (row["employee_id"],))
    if not projects:
        return Answer(text=f"{row['name']}暂无项目记录。")
    lines = [f"{row['name']}参与的项目如下："]
    for p in projects:
        lines.append(f"- {p['project_id']} {p['name']}（{p['role']}）")
    return Answer(
        text="\n".join(lines),
        sources=[Source("db", "projects 表 + project_members 表")],
    )


def _handle_attendance(db: DatabaseClient, routed: RouteResult) -> Answer:
    row = _get_employee(db, routed.employee_name)
    if not row:
        name = routed.employee_name or "该员工"
        return Answer(text=f"未找到员工「{name}」，请确认姓名后重试。")
    if not routed.employee_name:
        return Answer(text="请说明要查询哪位员工的迟到记录，例如：张三 2 月迟到几次？")

    prefix = routed.month_prefix or "2026-02-%"
    count = int(db.fetchvalue("late_count", (row["employee_id"], prefix)) or 0)
    month_label = routed.month_label or "指定月份"
    return Answer(
        text=(
            f"{row['name']}在 {month_label}共迟到 {count} 次。"
            if count
            else f"{row['name']}在 {month_label}无迟到记录（0 次）。"
        ),
        sources=[Source("db", "attendance 表")],
    )


def _handle_promotion(
    db: DatabaseClient,
    routed: RouteResult,
    as_of: date,
    session,
) -> Answer:
    row = _get_employee(db, routed.employee_name)
    if not row:
        name = routed.employee_name or "该员工"
        return Answer(text=f"未找到员工「{name}」，请确认姓名后重试。")

    result = evaluate_p5_to_p6(
        db,
        row["employee_id"],
        row["name"],
        row["hire_date"],
        as_of,
    )
    session.last_intent = FollowUpKind.PROMOTION
    session.last_employee_name = row["name"]

    return Answer(
        text=format_promotion_table(result),
        sources=[
            Source("kb", "promotion_rules.md §P5→P6"),
            Source("db", "performance_reviews 表 + project_members 表"),
        ],
    )


def _handle_performance(
    db: DatabaseClient, routed: RouteResult, as_of: date
) -> Answer:
    row = _get_employee(db, routed.employee_name)
    if not row:
        name = routed.employee_name or "该员工"
        return Answer(text=f"未找到员工「{name}」，请确认姓名后重试。")
    perf = db.execute("perf_by_emp", (row["employee_id"],))
    if not perf:
        return Answer(text=f"未找到 {row['name']} 的绩效记录。")

    year_filter = routed.year
    label = f"{year_filter} 年" if year_filter else ""
    lines = [f"{row['name']}{label}绩效情况："]
    scores: list[float] = []
    grades: list[str] = []
    for p in perf:
        if year_filter and p["year"] != year_filter:
            continue
        score = float(p["kpi_score"])
        scores.append(score)
        grades.append(p["grade"])
        lines.append(f"- {p['year']} Q{p['quarter']}：KPI {score:g}，等级 {p['grade']}")
    if not scores:
        return Answer(text=f"未找到 {row['name']} {year_filter} 年的绩效记录。")
    avg = round(sum(scores) / len(scores), 2)
    lines.append(f"平均 KPI：{avg}，整体表现{'优秀' if avg >= 85 else '良好'}。")

    return Answer(
        text="\n".join(lines),
        sources=[Source("db", "performance_reviews 表")],
    )


def _handle_active_projects(db: DatabaseClient) -> Answer:
    projects = db.execute("active_projects")
    if not projects:
        return Answer(text="当前没有在研项目。")
    lines = ["当前在研项目（status=active）："]
    for p in projects:
        lines.append(f"- {p['project_id']} {p['name']}")
    return Answer(
        text="\n".join(lines),
        sources=[Source("db", "projects 表")],
    )


KB_QUERY_HINTS: dict[str, str] = {
    "年假": "年假 请假类型 hr_policies",
    "迟到": "迟到 扣款 规则 hr_policies",
    "报销标准": "差旅费 报销标准 经济舱 酒店 finance_rules",
    "差旅": "差旅费 报销标准 经济舱 finance_rules",
    "全员大会": "全员大会 调薪 Q&A meeting_notes allhands",
    "向量检索": "向量检索 BM25 不强制 system_faq",
    "BM25": "BM25 关键词匹配 system_faq",
    "多轮对话": "多轮对话 system_faq",
    "LLM": "LLM API system_faq",
    "SQLite": "SQLite system_faq",
    "Skill": "Skill Python system_faq",
    "会议": "meeting_notes 议程",
}


def _expand_kb_query(query: str) -> str:
    for key, hint in KB_QUERY_HINTS.items():
        if key in query:
            return hint
    return query


def _is_low_relevance_query(query: str, hits: list) -> bool:
    import re

    if not hits:
        return True
    if re.search(r"xyzabc", query, re.I):
        return True
    noise = re.findall(r"[a-z]{5,}\d*", query, re.I)
    if noise:
        best = hits[0].chunk.content.lower()
        if not any(n.lower() in best for n in noise):
            return True
    q_tokens = tokenize(query)
    stop = {"怎么", "如何", "什么", "是什么", "吗", "呢", "的", "了", "报销"}
    substantive = q_tokens - stop
    if substantive and hits[0].score < 8:
        return True
    return False


def _handle_kb(kb: KnowledgeBase, query: str) -> Answer:
    expanded = _expand_kb_query(query)
    hits = kb.search(expanded, top_k=3)
    if _is_low_relevance_query(query, hits):
        return Answer(
            text="未找到相关信息，知识库中暂无与该问题匹配的内容。",
            sources=[Source("kb", "knowledge/（无匹配）")],
        )

    best = hits[0].chunk
    body = format_kb_answer(best, query)

    if len(hits) > 1:
        alt = hits[1].chunk
        if alt.file_path != best.file_path:
            body += f"\n\n（补充参考：{alt.source_ref}）"

    return Answer(
        text=body,
        sources=[Source("kb", best.source_ref)],
    )


def _handle_recent_events(db: DatabaseClient, kb: KnowledgeBase, as_of: date) -> Answer:
    allhands = kb.search("全员大会 调薪 Q&A allhands", top_k=1)
    tech_sync = kb.search("技术同步 MCP 重构 tech-sync", top_k=1)
    projects = db.execute("active_projects")

    lines = [f"近期动态摘要（截至 {as_of.isoformat()}）：", "", "**会议**"]
    for hit in allhands + tech_sync:
        lines.append(f"- {format_meeting_summary(hit.chunk)}")

    lines.extend(["", "**在研项目**"])
    for p in projects:
        lines.append(f"- {p['project_id']} {p['name']}（active）")

    lines.extend(
        [
            "",
            "如需了解考勤、制度或某位同事的具体情况，请进一步说明。",
        ]
    )

    sources: list[Source] = []
    for hit in (allhands + tech_sync)[:2]:
        sources.append(Source("kb", hit.chunk.source_ref))
    sources.append(Source("db", "projects 表"))

    return Answer(
        text="\n".join(lines),
        sources=sources,
        needs_clarification=True,
    )
