import os
import subprocess
import sys
from pathlib import Path

import pytest

from enterprise_qa import answer
from enterprise_qa.session import reset_session

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "enterprise-qa-data"


def test_cli_smoke():
    result = subprocess.run(
        [sys.executable, "-m", "enterprise_qa", "张三的部门是什么？"],
        cwd=ROOT / "enterprise-qa",
        env={**os.environ, "PYTHONPATH": "src"},
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0
    assert "研发部" in result.stdout
    assert "来源" in result.stdout


def test_cli_verbose_audit(capsys):
    from enterprise_qa.audit import set_verbose
    from enterprise_qa.engine import answer as ans

    set_verbose(True)
    ans(
        "张三的部门是什么？",
        db_path=str(DATA / "enterprise.db"),
        kb_path=str(DATA / "knowledge"),
        verbose=True,
    )
    captured = capsys.readouterr()
    assert "[audit]" in captured.err


def test_cli_help():
    result = subprocess.run(
        [sys.executable, "-m", "enterprise_qa"],
        cwd=ROOT / "enterprise-qa",
        env={**os.environ, "PYTHONPATH": "src"},
        capture_output=True,
        text=True,
    )
    assert result.returncode == 1
    assert "usage" in result.stdout.lower() or "usage" in result.stderr.lower()


def test_multi_turn_promotion(qa):
    reset_session()
    qa("王五符合 P5 晋升 P6 条件吗？")
    text = qa("那张三呢？")
    assert "张三" in text
    assert ("不符合" in text or "符合" in text)


def test_multi_turn_department(qa):
    reset_session()
    qa("张三的部门是什么？")
    text = qa("那李四呢？")
    assert "李四" in text
    assert "研发部" in text
