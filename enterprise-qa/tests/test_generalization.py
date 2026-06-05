import pytest

EXTRA = [
    ("李四的邮箱是什么？", ["lisi@company.com"]),
    ("产品部有多少人？", ["3"]),
    ("钱七符合 P5 晋升 P6 条件吗？", ["不符合", "85"]),
    ("差旅费报销标准是什么？", ["经济舱", "500"]),
    ("有哪些在研项目？", ["PRJ-001", "PRJ-003"]),
    ("3 月全员大会说了什么？", ["调薪", "15%"]),
    ("张三 2025 年绩效如何？", ["A", "89"]),
]


@pytest.mark.parametrize("q,keywords", EXTRA)
def test_generalization(qa, q, keywords):
    text = qa(q)
    assert any(k in text for k in keywords), text
    assert "来源" in text
