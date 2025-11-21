from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Optional

from .manager import JobManager
from .runner import JobRunner


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Python job queue manager")
    parser.add_argument(
        "--db",
        default=Path("data/job_queue.db"),
        type=Path,
        help="Path to the SQLite database file.",
    )
    parser.add_argument(
        "--logs-dir",
        default=Path("logs"),
        type=Path,
        help="Directory used for job logs.",
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        help="Logging level (DEBUG, INFO, WARNING, ERROR).",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    add_parser = subparsers.add_parser("add", help="Add a job to the queue")
    add_parser.add_argument("name", help="Logical job name")
    add_parser.add_argument("command", help="Command to execute inside the job")
    add_parser.add_argument(
        "--venv",
        dest="venv_path",
        type=str,
        help="Optional path to the virtual environment to activate",
    )
    add_parser.add_argument(
        "--workdir",
        type=str,
        help="Working directory for the job command",
    )

    list_parser = subparsers.add_parser("list", help="List queued jobs")
    list_parser.add_argument("--limit", type=int, help="Maximum number of jobs to display")

    worker_parser = subparsers.add_parser("worker", help="Start the worker loop")
    worker_parser.add_argument(
        "--poll",
        dest="poll_interval",
        type=float,
        default=2.0,
        help="Seconds between queue polls when idle",
    )

    return parser


def configure_logging(level: str) -> None:
    logging.basicConfig(
        level=getattr(logging, level.upper(), logging.INFO),
        format="%(asctime)s [%(levelname)s] %(message)s",
    )


def handle_add(args: argparse.Namespace) -> None:
    manager = JobManager(args.db, args.logs_dir)
    job = manager.add_job(
        name=args.name,
        command=args.command,
        venv_path=args.venv_path,
        workdir=args.workdir,
    )
    logging.info("Queued job %s (%s)", job.name, job.id)
    print(job.id)


def handle_list(args: argparse.Namespace) -> None:
    manager = JobManager(args.db, args.logs_dir)
    jobs = manager.list_jobs(limit=args.limit)
    for job in jobs:
        print(f"{job.id}\t{job.status}\t{job.name}\t{job.command}")


def handle_worker(args: argparse.Namespace) -> None:
    manager = JobManager(args.db, args.logs_dir)
    runner = JobRunner(manager=manager, poll_interval=args.poll_interval)
    runner.loop()


def main(argv: Optional[list[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    configure_logging(args.log_level)
    command = args.command
    if command == "add":
        handle_add(args)
    elif command == "list":
        handle_list(args)
    elif command == "worker":
        handle_worker(args)
    else:  # pragma: no cover - argparse enforces options
        parser.error(f"Unknown command: {command}")


if __name__ == "__main__":
    main()
