from __future__ import annotations

import logging
import os
import subprocess
import time
from pathlib import Path
from typing import Optional

from .manager import JobManager
from .models import Job
from .notifier import NotificationService


class JobRunner:
    def __init__(
        self,
        manager: JobManager,
        poll_interval: float = 2.0,
        notifier: Optional[NotificationService] = None,
    ) -> None:
        self.manager = manager
        self.poll_interval = poll_interval
        self.notifier = notifier or NotificationService()

    def loop(self) -> None:
        logging.info("Starting job runner loop")
        while True:
            job = self.manager.fetch_next_job()
            if not job:
                time.sleep(self.poll_interval)
                continue
            self._run_job(job)

    def _run_job(self, job: Job) -> None:
        logging.info("Starting job %s (%s)", job.name, job.id)
        self.manager.mark_running(job.id)
        exit_code, error_message = self._execute(job)
        if exit_code == 0:
            self.manager.mark_success(job.id)
            self.notifier.notify(
                title="Job completed",
                message=f"{job.name} finished successfully.",
            )
            logging.info("Job %s completed", job.id)
        else:
            self.manager.mark_failed(job.id, error_message or f"exit code {exit_code}")
            self.notifier.notify(
                title="Job failed",
                message=f"{job.name} failed ({error_message or exit_code})",
            )
            logging.error("Job %s failed: %s", job.id, error_message)

    def _execute(self, job: Job) -> tuple[int, Optional[str]]:
        env = os.environ.copy()
        if job.venv_path:
            scripts_dir = Path(job.venv_path) / ("Scripts" if os.name == "nt" else "bin")
            env["VIRTUAL_ENV"] = job.venv_path
            env["PATH"] = str(scripts_dir) + os.pathsep + env.get("PATH", "")
        cwd = job.workdir or None
        Path(job.log_path).parent.mkdir(parents=True, exist_ok=True)
        with open(job.log_path, "w", encoding="utf-8") as log_file:
            process = subprocess.Popen(
                job.command,
                shell=True,
                cwd=cwd,
                env=env,
                stdout=log_file,
                stderr=subprocess.STDOUT,
            )
            exit_code = process.wait()
        error_message = None
        if exit_code != 0:
            error_message = f"Process exited with code {exit_code}"
        return exit_code, error_message
