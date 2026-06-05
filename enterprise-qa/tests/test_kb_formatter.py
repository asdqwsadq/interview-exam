from enterprise_qa.kb.formatter import format_kb_answer, format_meeting_summary
from enterprise_qa.kb.indexer import Chunk


def test_format_annual_leave():
    chunk = Chunk(
        file_path="hr_policies.md",
        heading="请假类型",
        content="年假 5 天 15 天",
        priority=10,
    )
    text = format_kb_answer(chunk, "年假怎么计算")
    assert "5 天" in text
    assert "15 天" in text
    assert "人事制度" in text


def test_format_late_rules():
    chunk = Chunk(
        file_path="hr_policies.md",
        heading="迟到规则",
        content="4-6 次 50 元",
        priority=10,
    )
    text = format_kb_answer(chunk, "迟到几次扣钱")
    assert "50" in text
    assert "4" in text


def test_format_meeting_allhands():
    chunk = Chunk(
        file_path="meeting_notes/2026-03-01-allhands.md",
        heading="议程四：Q&A",
        content="**Q1: 今年有调薪计划吗？**\n**CEO**: 4 月启动年度调薪，预算 15%",
        priority=3,
    )
    text = format_meeting_summary(chunk)
    assert "调薪" in text or "15" in text
