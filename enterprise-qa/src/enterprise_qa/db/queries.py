from __future__ import annotations

from enterprise_qa.audit import log_step

QUERIES: dict[str, str] = {
    "employee_by_name": (
        "SELECT employee_id, name, department, level, hire_date, manager_id, email, status "
        "FROM employees WHERE name = ?"
    ),
    "employee_by_id": (
        "SELECT employee_id, name, department, level, hire_date, manager_id, email, status "
        "FROM employees WHERE employee_id = ?"
    ),
    "manager_name": "SELECT name FROM employees WHERE employee_id = ?",
    "dept_count": (
        "SELECT COUNT(*) AS cnt FROM employees WHERE department = ? AND status = 'active'"
    ),
    "dept_members": (
        "SELECT name FROM employees WHERE department = ? AND status = 'active' ORDER BY name"
    ),
    "projects_for_emp": (
        "SELECT p.project_id, p.name, pm.role "
        "FROM project_members pm "
        "JOIN projects p ON p.project_id = pm.project_id "
        "WHERE pm.employee_id = ? "
        "ORDER BY p.project_id"
    ),
    "late_count": (
        "SELECT COUNT(*) AS cnt FROM attendance "
        "WHERE employee_id = ? AND status = 'late' AND date LIKE ?"
    ),
    "perf_by_emp": (
        "SELECT year, quarter, kpi_score, grade FROM performance_reviews "
        "WHERE employee_id = ? ORDER BY year, quarter"
    ),
    "project_count_for_emp": (
        "SELECT COUNT(*) AS cnt FROM project_members WHERE employee_id = ?"
    ),
    "project_details_for_emp": (
        "SELECT p.project_id, p.name, pm.role "
        "FROM project_members pm "
        "JOIN projects p ON p.project_id = pm.project_id "
        "WHERE pm.employee_id = ?"
    ),
    "active_projects": (
        "SELECT project_id, name FROM projects WHERE status = 'active' ORDER BY project_id"
    ),
}


def get_query(name: str) -> str:
    if name not in QUERIES:
        raise KeyError(f"Unknown query: {name}")
    query = QUERIES[name]
    log_step("query_registry", query_id=name)
    return query
