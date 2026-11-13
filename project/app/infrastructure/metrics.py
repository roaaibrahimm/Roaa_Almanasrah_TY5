"""Aggregate counters and latency; no request content or customer identifiers."""
from __future__ import annotations

from collections import defaultdict
from threading import Lock


class Metrics:
    def __init__(self):
        self._lock = Lock()
        self._values: dict = defaultdict(lambda: {"requests": 0, "errors": 0, "seconds": 0.0})

    def record(self, endpoint: str, status: int, seconds: float) -> None:
        with self._lock:
            row = self._values[endpoint]
            row["requests"] += 1
            row["errors"] += int(status >= 400)
            row["seconds"] += seconds

    def snapshot(self) -> dict:
        with self._lock:
            return {k: dict(v) for k, v in self._values.items()}
