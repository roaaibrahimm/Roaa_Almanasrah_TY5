"""Logging: one format for the whole app, level from LOG_LEVEL.

    from app.logging_setup import get_logger
    log = get_logger(__name__)
    log.info("indexed %d chunks from %s", n, file_name)

Logs go to stdout, so `docker compose logs app` shows them. Log what you will need to debug
(route chosen per file, retrieval scores, refusals, action decisions, timings); never log
secrets. Logs are your first evidence when you analyse failures.
"""
from __future__ import annotations

import logging
import sys

_FORMAT = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"
_configured = False


def setup_logging(level: str = "INFO") -> None:
    global _configured
    if _configured:
        return
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(_FORMAT, datefmt="%Y-%m-%d %H:%M:%S"))
    root = logging.getLogger()
    root.handlers[:] = [handler]
    root.setLevel(level)
    for noisy in ("httpx", "httpcore", "urllib3"):
        logging.getLogger(noisy).setLevel(logging.WARNING)
    _configured = True


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
