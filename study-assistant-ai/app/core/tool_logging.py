"""
Logs every tool call the agent makes — search, extraction, generation,
file reading, and backend writes — as a structured JSON line with a
timestamp, so the log survives an AI service restart (it's a file on disk,
not in-memory) and can be inspected or replayed for a demo.
"""

import functools
import json
import logging
import time
import uuid
from collections import deque
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

LOG_DIR = Path(__file__).resolve().parent.parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
TOOL_LOG_FILE = LOG_DIR / "tool_calls.log"

logger = logging.getLogger("ai.tool_calls")

# Small in-memory ring buffer too, so the /tool-logs endpoint can return
# recent entries instantly without re-reading the file from disk each time.
_recent_calls: deque[dict] = deque(maxlen=500)

_REDACT_KEYS = {"access_token", "authorization", "api_key", "password"}


def _redact(value: Any) -> Any:
    if isinstance(value, dict):
        return {k: ("***" if k.lower() in _REDACT_KEYS else _redact(v)) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_redact(v) for v in value]
    if isinstance(value, str) and len(value) > 300:
        return value[:300] + "…"
    return value


def _write_entry(entry: dict) -> None:
    _recent_calls.appendleft(entry)
    try:
        with TOOL_LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, default=str) + "\n")
    except OSError as exc:  # noqa: BLE001 — logging must never break the actual tool call
        logger.warning("Could not write tool-call log entry: %s", exc)


def log_tool_call(tool_name: str):
    """Decorator: wraps a function as a logged 'tool call' with timing."""

    def decorator(fn):
        @functools.wraps(fn)
        def wrapper(*args, **kwargs):
            call_id = str(uuid.uuid4())
            started_at = datetime.now(timezone.utc)
            start = time.perf_counter()
            entry = {
                "call_id": call_id,
                "tool": tool_name,
                "started_at": started_at.isoformat(),
                "args": _redact({"args": [repr(a)[:200] for a in args], "kwargs": kwargs}),
            }
            try:
                result = fn(*args, **kwargs)
                entry["status"] = "success"
                return result
            except Exception as exc:  # noqa: BLE001 — we re-raise, just logging first
                entry["status"] = "error"
                entry["error"] = f"{type(exc).__name__}: {exc}"
                raise
            finally:
                entry["duration_ms"] = round((time.perf_counter() - start) * 1000, 2)
                entry["finished_at"] = datetime.now(timezone.utc).isoformat()
                _write_entry(entry)
                logger.info(
                    "tool_call tool=%s status=%s duration_ms=%s",
                    tool_name,
                    entry["status"],
                    entry["duration_ms"],
                )

        return wrapper

    return decorator


def get_recent_tool_calls(limit: int = 50) -> list[dict]:
    return list(_recent_calls)[:limit]
