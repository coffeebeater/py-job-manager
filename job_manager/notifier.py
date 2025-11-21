from __future__ import annotations

import logging
import platform
from dataclasses import dataclass
from typing import Optional


@dataclass
class NotificationResult:
    via_toast: bool


class NotificationService:
    """Send notifications via Windows toast when available, otherwise log."""

    def __init__(self) -> None:
        self._toaster = None
        if platform.system() == "Windows":
            try:
                from win10toast import ToastNotifier  # type: ignore

                self._toaster = ToastNotifier()
            except Exception as exc:  # pragma: no cover - import failure is acceptable
                logging.warning("Toast notifications unavailable: %s", exc)

    def notify(self, title: str, message: str, duration: int = 5) -> NotificationResult:
        logging.info("%s - %s", title, message)
        via_toast = False
        if self._toaster:
            try:  # pragma: no cover - Windows only
                self._toaster.show_toast(title, message, duration=duration)
                via_toast = True
            except Exception as exc:
                logging.error("Failed to show toast notification: %s", exc)
        return NotificationResult(via_toast=via_toast)
