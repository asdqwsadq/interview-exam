import os
import sys
from unittest.mock import patch

import pytest

ROOT = os.path.join(os.path.dirname(__file__), "..")


def test_main_success(capsys):
    from enterprise_qa.__main__ import main

    db = os.path.abspath(os.path.join(ROOT, "..", "enterprise-qa-data", "enterprise.db"))
    kb = os.path.abspath(os.path.join(ROOT, "..", "enterprise-qa-data", "knowledge"))
    with patch.object(
        sys,
        "argv",
        ["enterprise_qa", "张三的部门是什么？", "--verbose"],
    ):
        with patch.dict(
            os.environ,
            {"ENTERPRISE_QA_DB_PATH": db, "ENTERPRISE_QA_KB_PATH": kb},
            clear=False,
        ):
            code = main()
    assert code == 0
    out = capsys.readouterr().out
    assert "研发部" in out


def test_main_blocked(capsys):
    from enterprise_qa.__main__ import main

    with patch.object(sys, "argv", ["enterprise_qa", "SELECT * FROM employees"]):
        code = main()
    assert code == 1


def test_main_reset_session(capsys):
    from enterprise_qa.__main__ import main

    with patch.object(
        sys,
        "argv",
        ["enterprise_qa", "--reset-session", "张三的部门是什么？"],
    ):
        code = main()
    assert code in (0, 1)
