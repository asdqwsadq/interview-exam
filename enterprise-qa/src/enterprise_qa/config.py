from __future__ import annotations

import os
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import yaml

DEFAULT_AS_OF_DATE = date(2026, 3, 27)


@dataclass
class Settings:
    db_path: Path
    kb_path: Path
    as_of_date: date = DEFAULT_AS_OF_DATE
    timezone: str = "Asia/Shanghai"
    verbose: bool = False


def _find_config_file() -> Path | None:
    candidates = [
        Path(os.environ.get("ENTERPRISE_QA_CONFIG", "")),
        Path.cwd() / "config.yaml",
        Path(__file__).resolve().parents[2] / "config.yaml",
    ]
    for path in candidates:
        if path and path.is_file():
            return path
    return None


def load_settings(
    db_path: str | None = None,
    kb_path: str | None = None,
    as_of_date: date | None = None,
    verbose: bool = False,
) -> Settings:
    file_cfg: dict = {}
    config_file = _find_config_file()
    if config_file:
        with config_file.open(encoding="utf-8") as fh:
            file_cfg = yaml.safe_load(fh) or {}

    db_default = file_cfg.get("database", {}).get("path", "./enterprise.db")
    kb_default = file_cfg.get("knowledge_base", {}).get("root_path", "./knowledge")

    resolved_db = Path(db_path or os.environ.get("ENTERPRISE_QA_DB_PATH", db_default))
    resolved_kb = Path(kb_path or os.environ.get("ENTERPRISE_QA_KB_PATH", kb_default))

    if not resolved_db.is_absolute():
        base = config_file.parent if config_file else Path.cwd()
        resolved_db = (base / resolved_db).resolve()
    if not resolved_kb.is_absolute():
        base = config_file.parent if config_file else Path.cwd()
        resolved_kb = (base / resolved_kb).resolve()

    return Settings(
        db_path=resolved_db,
        kb_path=resolved_kb,
        as_of_date=as_of_date or DEFAULT_AS_OF_DATE,
        timezone=file_cfg.get("timezone", "Asia/Shanghai"),
        verbose=verbose,
    )
