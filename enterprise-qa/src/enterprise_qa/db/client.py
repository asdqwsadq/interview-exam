from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from enterprise_qa.audit import log_step
from enterprise_qa.db.queries import get_query


class DatabaseError(Exception):
    pass


class DatabaseClient:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path

    def _connect(self) -> sqlite3.Connection:
        if not self.db_path.exists():
            raise DatabaseError(
                f"无法连接数据库，请检查 ENTERPRISE_QA_DB_PATH：{self.db_path}"
            )
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def execute(self, query_name: str, params: tuple[Any, ...] = ()) -> list[sqlite3.Row]:
        sql = get_query(query_name)
        log_step("db_execute", query_id=query_name, params=params)
        conn = self._connect()
        try:
            cur = conn.execute(sql, params)
            return cur.fetchall()
        finally:
            conn.close()

    def fetchone(self, query_name: str, params: tuple[Any, ...] = ()) -> sqlite3.Row | None:
        rows = self.execute(query_name, params)
        return rows[0] if rows else None

    def fetchvalue(self, query_name: str, params: tuple[Any, ...] = ()) -> Any:
        row = self.fetchone(query_name, params)
        if row is None:
            return None
        return next(iter(row))
