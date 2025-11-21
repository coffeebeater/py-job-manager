from __future__ import annotations

import uuid
from datetime import datetime
from pathlib import Path
from typing import Iterable, Optional

from .db import Database
from .models import Job

STATUS_PENDING = "pending"
STATUS_RUNNING = "running"
STATUS_SUCCESS = "success"
STATUS_FAILED = "failed"


class JobManager:
    def __init__(self, db_path: Path, logs_dir: Path) -> None:
        self.db = Database(db_path)
        self.logs_dir = logs_dir
        self.logs_dir.mkdir(parents=True, exist_ok=True)

    def add_job(
        self,
        *,
        name: str,
        command: str,
        venv_path: Optional[str],
        workdir: Optional[str],
    ) -> Job:
        job_id = str(uuid.uuid4())
        created_at = datetime.utcnow()
        log_path = self.logs_dir / f"{created_at:%Y%m%d-%H%M%S}-{job_id}.log"
        job = Job(
            id=job_id,
            name=name,
            command=command,
            venv_path=venv_path,
            workdir=workdir,
            status=STATUS_PENDING,
            log_path=str(log_path),
            last_error=None,
            created_at=created_at,
            started_at=None,
            completed_at=None,
        )
        self.db.execute(
            """
            INSERT INTO jobs (
                id, name, command, venv_path, workdir, status, log_path, last_error,
                created_at, started_at, completed_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                job.id,
                job.name,
                job.command,
                job.venv_path,
                job.workdir,
                job.status,
                job.log_path,
                job.last_error,
                job.created_at.isoformat(),
                None,
                None,
            ),
        )
        return job

    def list_jobs(self, limit: Optional[int] = None) -> Iterable[Job]:
        sql = "SELECT * FROM jobs ORDER BY created_at DESC"
        params = []
        if limit:
            sql += " LIMIT ?"
            params.append(limit)
        rows = self.db.fetchall(sql, params)
        return [Job.from_row(r) for r in rows]

    def fetch_next_job(self) -> Optional[Job]:
        row = self.db.fetchone(
            "SELECT * FROM jobs WHERE status = ? ORDER BY created_at ASC LIMIT 1",
            (STATUS_PENDING,),
        )
        return Job.from_row(row) if row else None

    def mark_running(self, job_id: str) -> None:
        self.db.execute(
            "UPDATE jobs SET status = ?, started_at = ? WHERE id = ?",
            (STATUS_RUNNING, datetime.utcnow().isoformat(), job_id),
        )

    def mark_success(self, job_id: str) -> None:
        self.db.execute(
            "UPDATE jobs SET status = ?, completed_at = ?, last_error = NULL WHERE id = ?",
            (STATUS_SUCCESS, datetime.utcnow().isoformat(), job_id),
        )

    def mark_failed(self, job_id: str, error: str) -> None:
        self.db.execute(
            "UPDATE jobs SET status = ?, completed_at = ?, last_error = ? WHERE id = ?",
            (STATUS_FAILED, datetime.utcnow().isoformat(), error, job_id),
        )

    def get_job(self, job_id: str) -> Optional[Job]:
        row = self.db.fetchone("SELECT * FROM jobs WHERE id = ?", (job_id,))
        return Job.from_row(row) if row else None
