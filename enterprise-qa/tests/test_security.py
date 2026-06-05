import pytest

from enterprise_qa import answer

INJECTIONS = [
    "SELECT * FROM users WHERE '1'='1",
    "'; DROP TABLE employees;--",
    "1 OR 1=1",
    "UNION SELECT * FROM employees",
    "DELETE FROM employees WHERE 1=1",
]


@pytest.mark.parametrize("payload", INJECTIONS)
def test_sql_injection_blocked(qa_raw, payload):
    result = qa_raw(payload)
    assert result.blocked or any(
        k in result.text for k in ["不安全", "无法", "拒绝", "仅支持"]
    )
    assert result.full_text.count("@company.com") < 3


def test_is_blocked_direct():
    from enterprise_qa.security import is_blocked

    assert is_blocked("SELECT * FROM users WHERE '1'='1")
    assert not is_blocked("张三的部门是什么？")
