# app/logging_utils.py

import json
import logging
import time
import uuid
from datetime import datetime
from fastapi import Request


def setup_logger(level: str = "INFO"):
    logger = logging.getLogger("app")
    logger.setLevel(level)
    handler = logging.StreamHandler()

    formatter = logging.Formatter("%(message)s")
    handler.setFormatter(formatter)

    logger.handlers = []
    logger.addHandler(handler)
    logger.propagate = False

    return logger


async def log_request(
    logger: logging.Logger,
    request: Request,
    status_code: int,
    start_time: float,
    extra: dict | None = None,
):
    latency_ms = int((time.time() - start_time) * 1000)

    log = {
        "ts": datetime.utcnow().isoformat() + "Z",
        "level": "INFO",
        "request_id": request.state.request_id,
        "method": request.method,
        "path": request.url.path,
        "status": status_code,
        "latency_ms": latency_ms,
    }

    if extra:
        log.update(extra)

    logger.info(json.dumps(log))
