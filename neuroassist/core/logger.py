"""Central logging (console + UI)."""
from __future__ import annotations

import logging
from typing import Callable


class UILogHandler(logging.Handler):
    """Log handler that forwards messages to UI event log."""

    def __init__(self, add_event_callback: Callable[[str], None]):
        super().__init__()
        self._add_event = add_event_callback

    def emit(self, record: logging.LogRecord) -> None:
        msg = self.format(record)
        try:
            self._add_event(msg)
        except Exception:
            pass


def setup_logging(add_event: Callable[[str], None] | None = None) -> None:
    """Configure root logger with console and optional UI handler."""
    root = logging.getLogger()
    root.setLevel(logging.INFO)
    if not root.handlers:
        fmt = logging.Formatter("[%(asctime)s] %(levelname)s: %(message)s")
        console = logging.StreamHandler()
        console.setFormatter(fmt)
        root.addHandler(console)
    if add_event:
        ui_handler = UILogHandler(add_event)
        ui_handler.setFormatter(logging.Formatter("%(message)s"))
        root.addHandler(ui_handler)
