from __future__ import annotations

from datetime import date

from enterprise_qa.config import DEFAULT_AS_OF_DATE
from enterprise_qa.db.client import DatabaseClient
from enterprise_qa.fusion.promotion import evaluate_p5_to_p6


def evaluate_p5_to_p6_by_name(
    db: DatabaseClient,
    name: str,
    as_of: date = DEFAULT_AS_OF_DATE,
):
    row = db.fetchone("employee_by_name", (name,))
    if not row:
        raise ValueError(f"employee not found: {name}")
    return evaluate_p5_to_p6(
        db,
        row["employee_id"],
        row["name"],
        row["hire_date"],
        as_of,
    )
