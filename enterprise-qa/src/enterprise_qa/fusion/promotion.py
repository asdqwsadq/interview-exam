from __future__ import annotations

from datetime import date, datetime
from typing import TYPE_CHECKING

from enterprise_qa.config import DEFAULT_AS_OF_DATE
from enterprise_qa.models import ConditionCheck, PromotionResult

if TYPE_CHECKING:
    from enterprise_qa.db.client import DatabaseClient

ROLE_LABELS = {"lead": "lead/负责人", "core": "core/核心", "contributor": "contributor/参与"}


def _years_since(hire_date_str: str, as_of: date) -> float:
    hire = datetime.strptime(hire_date_str, "%Y-%m-%d").date()
    days = (as_of - hire).days
    return round(days / 365.25, 1)


def evaluate_p5_to_p6(
    db: DatabaseClient,
    employee_id: str,
    employee_name: str,
    hire_date: str,
    as_of: date = DEFAULT_AS_OF_DATE,
) -> PromotionResult:
    checks: list[ConditionCheck] = []

    years = _years_since(hire_date, as_of)
    tenure_ok = years >= 1.0
    checks.append(
        ConditionCheck(
            name="入职年限",
            required="满 1 年",
            actual=f"{hire_date} 入职（约 {years} 年）",
            passed=tenure_ok,
        )
    )

    perf_rows = db.execute("perf_by_emp", (employee_id,))
    sorted_rows = sorted(perf_rows, key=lambda r: (r["year"], r["quarter"]))
    last_two_rows = sorted_rows[-2:]
    last_two = [float(r["kpi_score"]) for r in last_two_rows]
    if len(last_two) >= 2:
        kpi_detail = ", ".join(
            f"{r['year']} Q{r['quarter']}={float(r['kpi_score']):g}"
            for r in last_two_rows
        )
        kpi_ok = all(s >= 85 for s in last_two)
    else:
        kpi_detail = "不足 2 个季度数据"
        kpi_ok = False
    checks.append(
        ConditionCheck(
            name="连续 2 季度 KPI≥85",
            required="是",
            actual=kpi_detail if last_two else kpi_detail,
            passed=kpi_ok,
        )
    )

    project_rows = db.execute("project_details_for_emp", (employee_id,))
    project_count = len(project_rows)
    if project_rows:
        proj_detail = f"{project_count} 个（" + ", ".join(
            f"{r['project_id']} {r['role']}" for r in project_rows
        ) + "）"
    else:
        proj_detail = "0 个"
    proj_ok = project_count >= 3
    checks.append(
        ConditionCheck(
            name="主导或核心参与项目≥3",
            required="是",
            actual=proj_detail,
            passed=proj_ok,
        )
    )

    eligible = all(c.passed for c in checks)
    return PromotionResult(
        employee_name=employee_name,
        from_level="P5",
        to_level="P6",
        eligible=eligible,
        checks=checks,
    )


def format_promotion_table(result: PromotionResult) -> str:
    status = "符合" if result.eligible else "不符合"
    lines = [
        f"{result.employee_name}目前{status} {result.from_level}→{result.to_level} 晋升条件。",
        "",
        "分析如下：",
        "| 条件 | 要求 | 实际情况 | 结果 |",
        "|------|------|---------|------|",
    ]
    for c in result.checks:
        mark = "✓" if c.passed else "✗"
        lines.append(f"| {c.name} | {c.required} | {c.actual} | {mark} |")

    if not result.eligible:
        lines.extend(["", "建议：提升绩效表现，争取参与更多项目。"])
    return "\n".join(lines)
