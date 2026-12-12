"""QueryPilot AI FastAPI application entrypoint (Vercel serverless compatible)."""

from __future__ import annotations

import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from config import settings
from routes.query import router as query_router
from routes.schema import router as schema_router
from routes.system import router as system_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)
logger = logging.getLogger("querypilot")

app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Ask in English. Get answers in SQL. Read-only AI SQL Copilot.",
    docs_url="/docs" if settings.enable_docs else None,
    redoc_url="/redoc" if settings.enable_docs else None,
    openapi_url="/openapi.json" if settings.enable_docs else None,
)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    """Attach a unique request ID and emit structured logs without secrets or prompts."""
    request_id = request.headers.get("x-request-id") or str(uuid.uuid4())
    started = time.perf_counter()
    try:
        response = await call_next(request)
    except Exception:
        elapsed_ms = round((time.perf_counter() - started) * 1000.0, 2)
        logger.exception(
            "request_failed request_id=%s method=%s path=%s elapsed_ms=%s",
            request_id,
            request.method,
            request.url.path,
            elapsed_ms,
        )
        return JSONResponse(
            status_code=500,
            content={"detail": "An unexpected internal server error occurred."},
            headers={"X-Request-ID": request_id},
        )

    elapsed_ms = round((time.perf_counter() - started) * 1000.0, 2)
    response.headers["X-Request-ID"] = request_id
    logger.info(
        "request_completed request_id=%s method=%s path=%s status=%s elapsed_ms=%s",
        request_id,
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response


app.include_router(system_router)
app.include_router(schema_router)
app.include_router(query_router)

