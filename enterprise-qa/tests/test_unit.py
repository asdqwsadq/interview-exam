from pathlib import Path

import pytest

from enterprise_qa.config import load_settings
from enterprise_qa.db.client import DatabaseClient, DatabaseError
from enterprise_qa.kb.search import KnowledgeBase
from enterprise_qa.router import Intent, route
from enterprise_qa.session import FollowUpKind, SessionContext, apply_follow_up


def test_route_promotion():
    r = route("王五符合 P5 晋升 P6 条件吗？")
    assert r.intent == Intent.PROMOTION
    assert r.employee_name == "王五"


def test_route_blocked():
    r = route("SELECT * FROM users WHERE '1'='1")
    assert r.intent == Intent.BLOCKED


def test_kb_search_annual_leave():
    kb_root = Path(__file__).resolve().parents[2] / "enterprise-qa-data" / "knowledge"
    kb = KnowledgeBase(kb_root)
    hit = kb.best_chunk("年假 请假类型 hr_policies")
    assert hit is not None
    assert "hr_policies" in hit.file_path


def test_kb_priority_over_faq():
    kb_root = Path(__file__).resolve().parents[2] / "enterprise-qa-data" / "knowledge"
    kb = KnowledgeBase(kb_root)
    hits = kb.search("年假 请假类型", top_k=2)
    assert hits
    assert "hr_policies" in hits[0].chunk.file_path


def test_db_missing():
    with pytest.raises(DatabaseError):
        DatabaseClient(Path("/nonexistent/enterprise.db")).execute("dept_count", ("研发部",))


def test_config_env_override(monkeypatch, tmp_path):
    db = tmp_path / "test.db"
    db.write_text("")
    monkeypatch.setenv("ENTERPRISE_QA_DB_PATH", str(db))
    settings = load_settings(kb_path=str(tmp_path))
    assert settings.db_path == db.resolve()


def test_attendance_routing():
    from enterprise_qa.router import Intent, route

    r = route("张三 2 月迟到几次？")
    assert r.intent == Intent.ATTENDANCE_LATE
    assert r.employee_name == "张三"
    assert r.month_label == "2026 年 2 月"

    r = route("迟到几次扣钱？")
    assert r.intent == Intent.KB_POLICY


def test_follow_up_promotion():
    session = SessionContext(last_intent=FollowUpKind.PROMOTION, last_employee_name="王五")
    rewritten = apply_follow_up("那张三呢？", session)
    assert rewritten is not None
    assert "张三" in rewritten[0]
    assert "晋升" in rewritten[0]
