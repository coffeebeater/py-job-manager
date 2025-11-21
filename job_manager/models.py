from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Job:
    id: str
    name: str
    command: str
    venv_path: Optional[str]
    workdir: Optional[str]
    status: str
    log_path: str
    last_error: Optional[str]
    created_at: datetime
    started_at: Optional[datetime]
    completed_at: Optional[datetime]

    @classmethod
    def from_row(cls, row: dict) -> "Job":
        def parse_dt(value: Optional[str]) -> Optional[datetime]:
            return datetime.fromisoformat(value) if value else None

        return cls(
            id=row["id"],
            name=row["name"],
            command=row["command"],
            venv_path=row.get("venv_path"),
            workdir=row.get("workdir"),
            status=row["status"],
            log_path=row["log_path"],
            last_error=row.get("last_error"),
            created_at=parse_dt(row["created_at"]),
            started_at=parse_dt(row.get("started_at")),
            completed_at=parse_dt(row.get("completed_at")),
        )

    def to_dict(self) -> dict:
        def format_dt(value: Optional[datetime]) -> Optional[str]:
            return value.isoformat() if value else None

        return {
            "id": self.id,
            "name": self.name,
            "command": self.command,
            "venv_path": self.venv_path,
            "workdir": self.workdir,
            "status": self.status,
            "log_path": self.log_path,
            "last_error": self.last_error,
            "created_at": format_dt(self.created_at),
            "started_at": format_dt(self.started_at),
            "completed_at": format_dt(self.completed_at),
        }
