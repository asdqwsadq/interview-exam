from __future__ import annotations

import re
from dataclasses import dataclass
from enum import Enum, auto


class Intent(Enum):
    BLOCKED = auto()
    EMPLOYEE_BY_ID = auto()
    EMPLOYEE_ATTR = auto()
    DEPARTMENT_COUNT = auto()
    EMPLOYEE_PROJECTS = auto()
    ATTENDANCE_LATE = auto()
    PROMOTION = auto()
    PERFORMANCE = auto()
    ACTIVE_PROJECTS = auto()
    KB_POLICY = auto()
    RECENT_EVENTS = auto()
    UNKNOWN = auto()


@dataclass
class RouteResult:
    intent: Intent
    employee_name: str | None = None
    employee_id: str | None = None
    department: str | None = None
    attr: str | None = None
    month_prefix: str | None = None
    month_label: str | None = None
    kb_topic: str | None = None
    year: int | None = None


DEFAULT_AS_OF_YEAR = 2026
DEFAULT_AS_OF_MONTH = 3  # 2026-03-27


def parse_attendance_month(question: str) -> tuple[str, str] | None:
    """Return (sql_date_prefix, human_label)."""
    q = question
    if re.search(r"上个月|上月", q):
        return "2026-02-%", "2026 年 2 月"
    if re.search(r"二月|2\s*月", q):
        return "2026-02-%", "2026 年 2 月"
    m = re.search(r"(\d{1,2})\s*月", q)
    if m:
        month = int(m.group(1))
        if 1 <= month <= 12:
            return f"{DEFAULT_AS_OF_YEAR}-{month:02d}-%", f"{DEFAULT_AS_OF_YEAR} 年 {month} 月"
    return None


def is_attendance_count_question(question: str) -> bool:
    q = question
    if not re.search(r"迟到", q):
        return False
    name = extract_employee_name(q)
    # T04：问制度（扣钱/规则），无员工 → 不是考勤统计
    if re.search(r"扣款|扣钱|规则|制度|怎么办|如何|几次扣", q) and not name:
        return False
    if name and (
        re.search(r"几次|多少次|次数|多少|统计|情况|记录", q) or parse_attendance_month(q)
    ):
        return True
    return False


EMPLOYEE_NAMES = [
    "张三",
    "李四",
    "王五",
    "赵六",
    "钱七",
    "孙八",
    "周九",
    "吴十",
    "CEO",
    "离职员工",
]

DEPARTMENTS = ["研发部", "产品部", "市场部", "管理层"]


def extract_employee_name(question: str) -> str | None:
    for name in EMPLOYEE_NAMES:
        if name in question:
            return name
    return None


def extract_employee_id(question: str) -> str | None:
    match = re.search(r"EMP-\d{3}", question, re.I)
    if match:
        return match.group(0).upper()
    return None


def extract_department(question: str) -> str | None:
    for dept in DEPARTMENTS:
        if dept in question:
            return dept
    return None


def route(question: str) -> RouteResult:
    q = question.strip()

    if re.search(
        r"\b(SELECT|INSERT|UPDATE|DELETE|DROP|UNION)\b|';|--",
        q,
        re.I,
    ):
        return RouteResult(intent=Intent.BLOCKED)

    emp_id = extract_employee_id(q)
    if emp_id and re.search(r"查|查询|看看|信息", q):
        return RouteResult(intent=Intent.EMPLOYEE_BY_ID, employee_id=emp_id)

    if re.search(r"最近|什么事|有什么动态|发生了什么", q):
        return RouteResult(intent=Intent.RECENT_EVENTS)

    if re.search(r"晋升|升职|符合.*条件", q):
        name = extract_employee_name(q)
        if not name:
            return RouteResult(intent=Intent.KB_POLICY, kb_topic="晋升评定标准 P5 P6")
        return RouteResult(intent=Intent.PROMOTION, employee_name=name)

    if re.search(r"迟到", q):
        name = extract_employee_name(q)
        # T04：制度类（无员工名）
        if re.search(r"扣款|扣钱|规则|制度|怎么办|如何|几次扣", q) and not name:
            return RouteResult(intent=Intent.KB_POLICY, kb_topic=q)
        # T08：员工 + 次数/月份 → 考勤表
        if is_attendance_count_question(q):
            parsed = parse_attendance_month(q)
            if parsed:
                prefix, label = parsed
            else:
                prefix, label = "2026-02-%", "2026 年 2 月"
            return RouteResult(
                intent=Intent.ATTENDANCE_LATE,
                employee_name=name,
                month_prefix=prefix,
                month_label=label,
            )

    if re.search(r"负责.*项目|哪些项目|参与.*项目", q):
        name = extract_employee_name(q)
        return RouteResult(intent=Intent.EMPLOYEE_PROJECTS, employee_name=name)

    if re.search(r"在研|进行中", q) and "项目" in q:
        return RouteResult(intent=Intent.ACTIVE_PROJECTS)

    if re.search(r"绩效|KPI|考核", q):
        name = extract_employee_name(q)
        year_match = re.search(r"(20\d{2})\s*年?", q)
        year = int(year_match.group(1)) if year_match else None
        return RouteResult(intent=Intent.PERFORMANCE, employee_name=name, year=year)

    dept = extract_department(q)
    if dept and re.search(r"多少人|几个|人数|有几", q):
        return RouteResult(intent=Intent.DEPARTMENT_COUNT, department=dept)

    if re.search(r"上级|经理|主管|老板", q):
        name = extract_employee_name(q)
        return RouteResult(intent=Intent.EMPLOYEE_ATTR, employee_name=name, attr="manager")

    if re.search(r"邮箱|邮件|email", q, re.I):
        name = extract_employee_name(q)
        return RouteResult(intent=Intent.EMPLOYEE_ATTR, employee_name=name, attr="email")

    if re.search(r"部门", q):
        name = extract_employee_name(q)
        return RouteResult(intent=Intent.EMPLOYEE_ATTR, employee_name=name, attr="department")

    if re.search(r"年假|请假|迟到|扣款|加班|考勤|试用期|远程|五险一金|体检|宵夜", q):
        return RouteResult(intent=Intent.KB_POLICY, kb_topic=q)

    if re.search(r"报销|差旅|机票|酒店|招待费", q):
        return RouteResult(intent=Intent.KB_POLICY, kb_topic=q)

    if re.search(r"大会|纪要|全员|同步会", q) and not re.search(
        r"向量|BM25|Embedding|LLM|多轮|SQLite|Python|Skill|检索.*必须|必须.*检索",
        q,
        re.I,
    ):
        return RouteResult(intent=Intent.KB_POLICY, kb_topic=q)

    if re.search(
        r"向量检索|BM25|Embedding|embedding|关键词匹配|全文搜索|"
        r"多轮对话|LLM|外部.*API|SQLite|Skill.*Python|必须.*检索|检索.*必须",
        q,
        re.I,
    ):
        return RouteResult(intent=Intent.KB_POLICY, kb_topic=q)

    if re.search(r"技术栈|规范|开发流程|Code Review|PEP8", q, re.I):
        return RouteResult(intent=Intent.KB_POLICY, kb_topic=q)

    if re.search(r"晋升标准|职级|P4|P5|P6|P7", q):
        return RouteResult(intent=Intent.KB_POLICY, kb_topic=q)

    name = extract_employee_name(q)
    if name:
        return RouteResult(intent=Intent.EMPLOYEE_ATTR, employee_name=name, attr="department")

    return RouteResult(intent=Intent.UNKNOWN, kb_topic=q)
