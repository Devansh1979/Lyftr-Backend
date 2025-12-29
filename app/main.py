
import hmac
import hashlib
import json
from typing import Optional

import time
import uuid
from app.logging_utils import setup_logger, log_request


from fastapi import Request, HTTPException
from pydantic import BaseModel, Field, validator
from app.storage import insert_message

from fastapi import FastAPI, status
from fastapi.responses import JSONResponse

from app.config import settings
from app.models import init_db, get_db_connection
from fastapi import Query
from app.storage import get_messages, count_messages, get_stats

logger = setup_logger(settings.LOG_LEVEL)



app = FastAPI(title="Lyftr Backend Assignment")
@app.middleware("http")
async def logging_middleware(request: Request, call_next):
    start_time = time.time()

    # Generate unique request ID
    request.state.request_id = str(uuid.uuid4())

    response = await call_next(request)

    # Log request (generic)
    await log_request(
        logger=logger,
        request=request,
        status_code=response.status_code,
        start_time=start_time,
    )

    return response

class WebhookMessage(BaseModel):
    message_id: str = Field(..., min_length=1)
    from_: str = Field(..., alias="from")
    to: str
    ts: str
    text: Optional[str] = Field(default=None, max_length=4096)

    @validator("from_", "to")
    def validate_msisdn(cls, v):
        if not v.startswith("+") or not v[1:].isdigit():
            raise ValueError("Invalid MSISDN format")
        return v

    @validator("ts")
    def validate_ts(cls, v):
        if not v.endswith("Z"):
            raise ValueError("Timestamp must be UTC with Z suffix")
        return v
def verify_signature(raw_body: bytes, signature: str) -> bool:
    computed = hmac.new(
        key=settings.WEBHOOK_SECRET.encode(),
        msg=raw_body,
        digestmod=hashlib.sha256,
    ).hexdigest()

    return hmac.compare_digest(computed, signature)

@app.post("/webhook")
async def webhook(request: Request):
    # Read raw body
    raw_body = await request.body()

    # Get signature header
    signature = request.headers.get("X-Signature")
    if not signature:
        raise HTTPException(status_code=401, detail="invalid signature")

    # Verify signature
    if not verify_signature(raw_body, signature):
        raise HTTPException(status_code=401, detail="invalid signature")

    # Parse and validate JSON
    try:
        payload_dict = json.loads(raw_body.decode("utf-8"))
        payload = WebhookMessage(**payload_dict)
    except Exception as e:
        # FastAPI expects 422 for validation errors
        raise HTTPException(status_code=422, detail=str(e))

    # Insert message (idempotent)
    inserted = insert_message(
        message_id=payload.message_id,
        from_msisdn=payload.from_,
        to_msisdn=payload.to,
        ts=payload.ts,
        text=payload.text,
    )

    # Always return success (even for duplicates)
    return {"status": "ok"}

@app.get("/messages")
def list_messages(
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
    from_: str | None = Query(None, alias="from"),
    since: str | None = None,
    q: str | None = None,
):
    data = get_messages(
        limit=limit,
        offset=offset,
        from_filter=from_,
        since=since,
        q=q,
    )

    total = count_messages(
        from_filter=from_,
        since=since,
        q=q,
    )

    return {
        "data": data,
        "total": total,
        "limit": limit,
        "offset": offset,
    }

@app.get("/stats")
def stats():
    return get_stats()




@app.on_event("startup")
def on_startup():
    """
    Runs once when the app starts.
    Initializes the database schema.
    """
    try:
        init_db()
    except Exception as e:
        # If DB init fails, app will still start,
        # but readiness check will fail
        print(f"DB initialization failed: {e}")


@app.get("/health/live")
def health_live():
    """
    Liveness probe: app is running
    """
    return {"status": "alive"}


@app.get("/health/ready")
def health_ready():
    """
    Readiness probe:
    - WEBHOOK_SECRET must be set
    - DB must be reachable
    """
    if not settings.ready:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "not ready", "reason": "WEBHOOK_SECRET not set"},
        )

    try:
        conn = get_db_connection()
        conn.execute("SELECT 1")
        conn.close()
    except Exception as e:
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "not ready", "reason": "database not reachable"},
        )

    return {"status": "ready"}
