from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any, Dict, Iterable, Optional


def ensure_directory(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)


class Database:
    """Simple SQLite wrapper for persisting jobs."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        ensure_directory(db_path)
        self._init_schema()

    def _init_schema(self) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS jobs (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    command TEXT NOT NULL,
                    venv_path TEXT,
                    workdir TEXT,
                    status TEXT NOT NULL,
                    log_path TEXT NOT NULL,
                    last_error TEXT,
                    created_at TEXT NOT NULL,
                    started_at TEXT,
                    completed_at TEXT
                );
                """
            )
            conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_jobs_status_created
                ON jobs(status, created_at);
                """
            )

    def execute(self, query: str, params: Iterable[Any] = ()) -> None:
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(query, tuple(params))
            conn.commit()

    def fetchone(self, query: str, params: Iterable[Any] = ()) -> Optional[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.execute(query, tuple(params))
            row = cur.fetchone()
            if not row:
                return None
            return dict(row)

    def fetchall(self, query: str, params: Iterable[Any] = ()) -> Iterable[Dict[str, Any]]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cur = conn.execute(query, tuple(params))
            rows = cur.fetchall()
            return [dict(r) for r in rows]
