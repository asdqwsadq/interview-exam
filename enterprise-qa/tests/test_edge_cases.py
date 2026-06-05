from pathlib import Path

import pytest

from enterprise_qa import answer
from enterprise_qa.db.queries import get_query

ROOT = Path(__file__).resolve().parents[2]
DB = ROOT / "enterprise-qa-data/enterprise.db"
KB = ROOT / "enterprise-qa-data/knowledge"


def _ask(q: str) -> str:
    return answer(q, db_path=str(DB), kb_path=str(KB)).full_text


def test_resigned_employee_lookup():
    text = _ask("查一下 EMP-009")
    assert "离职" in text


def test_employee_by_id_active_detail():
    text = _ask("查一下 EMP-001")
    assert "zhangsan" in text
    assert "研发部" in text


def test_promotion_without_name():
    text = _ask("符合晋升条件吗？")
    assert "晋升" in text or "P5" in text or "P6" in text


def test_department_missing():
    text = _ask("多少人？")
    assert "部门" in text or "未找到" in text or "指定" in text


def test_unknown_query_no_hits():
    text = _ask("asdfghjkl12345 是什么政策")
    assert "未找到" in text or "暂无" in text


def test_get_query_unknown():
    with pytest.raises(KeyError):
        get_query("nonexistent_query_xyz")
