"""
Logger: Relay's flight recorder.

Writes one structured record (a single JSON line) per Relay run to
logs/relay.log, so every success and failure is kept as evidence
that can be counted and analyzed later.
"""

import json
import logging
from datetime import datetime, timezone
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_FILE = LOG_DIR / "relay.log"


def _get_logger() -> logging.Logger:
    """Set up the file logger once, then reuse it."""
    logger = logging.getLogger("relay")
    if not logger.handlers:
        LOG_DIR.mkdir(exist_ok=True)
        handler = logging.FileHandler(LOG_FILE, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(message)s"))
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)
        logger.propagate = False  # keep log records out of the terminal output
    return logger


def log_run(instruction: str, result: dict) -> None:
    """Append one structured record describing a single Relay run."""
    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "level": "INFO" if result.get("success") else "WARNING",
        "instruction": instruction,
        **result,
    }
    _get_logger().log(
        logging.INFO if result.get("success") else logging.WARNING,
        json.dumps(record),
    )