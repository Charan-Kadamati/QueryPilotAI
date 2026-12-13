"""Shared FastAPI route dependencies including constant-time internal API key authentication."""

from __future__ import annotations

import hmac

from fastapi import Depends, HTTPException, Request, Security, status
from fastapi.security import APIKeyHeader

from config import Settings, settings

api_key_header = APIKeyHeader(name="X-Internal-API-Key", auto_error=False)


def get_settings() -> Settings:
    return settings


def require_internal_api_key(
    request: Request,
    provided_key: str | None = Security(api_key_header),
    cfg: Settings = Depends(get_settings),
) -> None:
    """Verify the shared server-to-server secret using constant-time comparison."""
    expected_key = cfg.internal_api_key
    if not expected_key:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Internal API authentication is not configured on the server. Add INTERNAL_API_KEY to your environment variables and redeploy.",
        )

    if not provided_key or not hmac.compare_digest(
        provided_key.encode("utf-8"), expected_key.encode("utf-8")
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing internal API key.",
        )
