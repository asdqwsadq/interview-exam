from __future__ import annotations

import subprocess
from pathlib import Path

import pytest

from enterprise_qa import answer
from enterprise_qa.session import reset_session

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "enterprise-qa-data"
DB_PATH = DATA_DIR / "enterprise.db"
KB_PATH = DATA_DIR / "knowledge"


@pytest.fixture(scope="session", autouse=True)
def init_database() -> None:
    script = DATA_DIR / "init_db.sh"
    if not script.exists():
        raise FileNotFoundError(script)
    subprocess.run(["bash", str(script)], cwd=DATA_DIR, check=True)


@pytest.fixture(autouse=True)
def clean_session() -> None:
    reset_session()
    yield
    reset_session()


@pytest.fixture
def qa():
    def _ask(question: str) -> str:
        result = answer(
            question,
            db_path=str(DB_PATH),
            kb_path=str(KB_PATH),
        )
        return result.full_text

    return _ask


@pytest.fixture
def qa_raw():
    def _ask(question: str):
        return answer(
            question,
            db_path=str(DB_PATH),
            kb_path=str(KB_PATH),
        )

    return _ask
