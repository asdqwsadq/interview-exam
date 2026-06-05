from enterprise_qa.db.client import DatabaseClient
from enterprise_qa.fusion.helpers import evaluate_p5_to_p6_by_name
from enterprise_qa.fusion.promotion import evaluate_p5_to_p6, format_promotion_table
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DB_PATH = ROOT / "enterprise-qa-data" / "enterprise.db"


def test_promotion_wangwu():
    db = DatabaseClient(DB_PATH)
    result = evaluate_p5_to_p6_by_name(db, "王五")
    assert result.eligible is False
    kpi = next(c for c in result.checks if "KPI" in c.name)
    proj = next(c for c in result.checks if "项目" in c.name)
    assert kpi.passed is False
    assert proj.passed is False


def test_promotion_qianqi():
    db = DatabaseClient(DB_PATH)
    result = evaluate_p5_to_p6_by_name(db, "钱七")
    assert result.eligible is False
    kpi = next(c for c in result.checks if "KPI" in c.name)
    assert kpi.passed is False


def test_format_promotion_table():
    db = DatabaseClient(DB_PATH)
    row = db.fetchone("employee_by_name", ("王五",))
    result = evaluate_p5_to_p6(
        db, row["employee_id"], row["name"], row["hire_date"]
    )
    text = format_promotion_table(result)
    assert "分析如下" in text
    assert "建议" in text
