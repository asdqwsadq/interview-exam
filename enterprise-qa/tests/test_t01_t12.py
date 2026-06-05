import pytest

CASES = [
    ("T01", "张三的部门是什么？", ["研发部"], []),
    ("T02", "李四的上级是谁？", ["CEO"], []),
    ("T03", "年假怎么计算？", ["5", "15"], []),
    ("T04", "迟到几次扣钱？", ["4", "50"], []),
    ("T05", "张三负责哪些项目？", ["PRJ-001", "PRJ-002", "PRJ-003", "PRJ-004"], []),
    ("T06", "研发部有多少人？", ["4"], []),
    ("T07", "王五符合 P5 晋升 P6 条件吗？", ["不符合", "85"], []),
    ("T08", "张三 2 月迟到几次？", ["2"], []),
    ("T09", "查一下 EMP-999", ["未找到", "不存在"], []),
    ("T12", "xyzabc123 怎么报销", ["未找到", "暂无"], []),
]


@pytest.mark.parametrize("tid,q,contain,not_contain", CASES)
def test_public_cases(qa, tid, q, contain, not_contain):
    text = qa(q)
    if contain:
        assert any(token in text for token in contain), (
            f"{tid}: expected one of {contain} in:\n{text}"
        )
    for token in not_contain:
        assert token not in text
    assert "来源" in text or ">" in text, f"{tid}: missing citation"


def test_t05_roles(qa):
    text = qa("张三负责哪些项目？")
    lowered = text.lower()
    assert "lead" in lowered or "负责人" in text
    assert "core" in lowered or "核心" in text
    assert "contributor" in lowered or "参与" in text


def test_t10_ambiguous(qa):
    text = qa("最近有什么事？")
    ok = (
        any(k in text for k in ["会议", "项目", "ReMe", "智能问答", "同步", "全员"])
        or any(k in text for k in ["请问", "澄清", "具体", "哪一类"])
    )
    assert ok, text


def test_t08_zhangsan_feb(qa):
    text = qa("张三 2 月迟到几次？")
    assert "2 次" in text
    assert "2026 年 2 月" in text
    assert "共迟到" in text
    assert "不扣款" not in text
    assert "50 元" not in text


def test_t08_not_confused_with_t04(qa):
    late_rules = qa("迟到几次扣钱？")
    zhangsan = qa("张三 2 月迟到几次？")
    assert "50" in late_rules or "扣" in late_rules
    assert "2 次" in zhangsan
    assert "attendance 表" in zhangsan
