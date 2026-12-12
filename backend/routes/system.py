"""System endpoints: root metadata, liveness health check, and dependency readiness."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Response, status

from config import Settings
from database import check_database_ready
from routes.dependencies import get_settings
from schemas import HealthResponse, ReadyResponse, RootResponse

router = APIRouter(tags=["System"])


@router.get("/", response_model=RootResponse)
async def root(cfg: Settings = Depends(get_settings)) -> RootResponse:
    """Return application name and version."""
    return RootResponse(
        name=cfg.app_name,
        version=cfg.app_version,
        status="ok",
    )


@router.get("/health", response_model=HealthResponse)
async def health(cfg: Settings = Depends(get_settings)) -> HealthResponse:
    """Application health check without external dependencies."""
    return HealthResponse(
        status="healthy",
        app_env=cfg.app_env,
        database_engine=cfg.database_engine,
    )


@router.get("/ready", response_model=ReadyResponse)
async def ready(
    response: Response,
    cfg: Settings = Depends(get_settings),
) -> ReadyResponse:
    """Verify database connectivity and configuration readiness without exposing secrets."""
    db_ok, db_message = check_database_ready(cfg)
    ai_configured = bool(cfg.gemini_api_key and cfg.gemini_model)
    redis_configured = bool(
        cfg.upstash_redis_rest_url and cfg.upstash_redis_rest_token
    )
    auth_configured = bool(cfg.internal_api_key)

    overall_ready = db_ok and auth_configured and (
        redis_configured if cfg.is_production else True
    )
    if not overall_ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return ReadyResponse(
        status="ready" if overall_ready else "degraded",
        database_ready=db_ok,
        database_engine=cfg.database_engine,
        ai_configured=ai_configured,
        rate_limiter_configured=redis_configured,
        details={
            "database": db_message,
            "ai": "Configured" if ai_configured else "GEMINI_API_KEY missing (manual SQL playground available)",
            "rate_limiter": "Upstash Redis configured"
            if redis_configured
            else ("Required in production" if cfg.is_production else "Development in-memory fallback"),
            "auth": "Configured" if auth_configured else "INTERNAL_API_KEY missing",
        },
    )
