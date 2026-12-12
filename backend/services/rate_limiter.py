"""Persistent rate limiting and daily quota tracking using Upstash Redis REST API."""

from __future__ import annotations

import hashlib
import hmac
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone

import httpx
from fastapi import Request

from config import Settings, settings
from schemas import UsageStatus

# Atomic Lua script checking BOTH user window limit and global daily limit before incrementing.
_AI_QUOTA_LUA = """
local user_key = KEYS[1]
local daily_key = KEYS[2]
local user_limit = tonumber(ARGV[1])
local user_window = tonumber(ARGV[2])
local daily_limit = tonumber(ARGV[3])
local daily_window = tonumber(ARGV[4])

local user_current = tonumber(redis.call('GET', user_key) or '0')
local daily_current = tonumber(redis.call('GET', daily_key) or '0')

if daily_current >= daily_limit then
  local daily_ttl = redis.call('TTL', daily_key)
  return {0, 'daily_quota_exceeded', daily_ttl, user_current, daily_current}
end

if user_current >= user_limit then
  local user_ttl = redis.call('TTL', user_key)
  return {0, 'user_rate_limit_exceeded', user_ttl, user_current, daily_current}
end

local next_user = redis.call('INCR', user_key)
if next_user == 1 then
  redis.call('EXPIRE', user_key, user_window)
end

local next_daily = redis.call('INCR', daily_key)
if next_daily == 1 then
  redis.call('EXPIRE', daily_key, daily_window)
end

return {1, 'ok', 0, next_user, next_daily}
"""

_SQL_QUOTA_LUA = """
local user_key = KEYS[1]
local limit = tonumber(ARGV[1])
local window = tonumber(ARGV[2])

local current = tonumber(redis.call('GET', user_key) or '0')
if current >= limit then
  local ttl = redis.call('TTL', user_key)
  return {0, 'sql_rate_limit_exceeded', ttl, current}
end

local next_val = redis.call('INCR', user_key)
if next_val == 1 then
  redis.call('EXPIRE', user_key, window)
end

return {1, 'ok', 0, next_val}
"""

# Local development/test fallback ONLY (never used when APP_ENV == 'production').
_DEV_LOCK = threading.Lock()
_DEV_WINDOW_COUNTERS: dict[str, tuple[int, float]] = {}
_DEV_DAILY_COUNTERS: dict[str, int] = {}


class RateLimitError(Exception):
    """Base rate limiting error."""


class RateLimitExceededError(RateLimitError):
    """Raised when a user or global quota limit is exceeded."""

    def __init__(self, message: str, retry_after: int = 60, is_daily_quota: bool = False):
        super().__init__(message)
        self.retry_after = max(1, retry_after)
        self.is_daily_quota = is_daily_quota


class RateLimiterUnavailableError(RateLimitError):
    """Raised when persistent rate limiting is unavailable in production."""


@dataclass(frozen=True)
class QuotaCheckResult:
    allowed: bool
    daily_used: int
    daily_remaining: int
    backend: str


def reset_dev_rate_limits() -> None:
    """Clear in-process dev/test counters (used by automated tests)."""
    with _DEV_LOCK:
        _DEV_WINDOW_COUNTERS.clear()
        _DEV_DAILY_COUNTERS.clear()


def get_client_identifier(request: Request, cfg: Settings | None = None) -> str:
    """Derive an anonymized client identifier from trusted platform metadata."""
    active_cfg = cfg or settings
    # Vercel sets and overwrites x-vercel-forwarded-for at the edge network.
    trusted_vercel_ip = request.headers.get("x-vercel-forwarded-for", "").split(",")[0].strip()
    client_ip = trusted_vercel_ip or (request.client.host if request.client else "unknown")
    secret = (active_cfg.internal_api_key or "querypilot-dev-salt").encode("utf-8")
    return hmac.new(secret, client_ip.encode("utf-8"), hashlib.sha256).hexdigest()[:24]


def _utc_day_key() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def _upstash_configured(cfg: Settings) -> bool:
    return bool(cfg.upstash_redis_rest_url and cfg.upstash_redis_rest_token)


async def _upstash_command(cfg: Settings, command: list[object]) -> object:
    headers = {
        "Authorization": f"Bearer {cfg.upstash_redis_rest_token}",
        "Content-Type": "application/json",
    }
    try:
        async with httpx.AsyncClient(timeout=4.0) as client:
            response = await client.post(
                cfg.upstash_redis_rest_url,
                headers=headers,
                json=command,
            )
        response.raise_for_status()
        payload = response.json()
        if isinstance(payload, dict) and "error" in payload:
            raise RateLimiterUnavailableError("Persistent rate limiter returned an error.")
        return payload.get("result") if isinstance(payload, dict) else payload
    except (httpx.HTTPError, ValueError, TypeError) as exc:
        raise RateLimiterUnavailableError(
            "Persistent rate limiting service is temporarily unavailable."
        ) from exc


def _dev_consume_ai(
    client_id: str, cfg: Settings, count_toward_daily: bool = True
) -> QuotaCheckResult:
    now = time.monotonic()
    day_key = f"ai_daily:{_utc_day_key()}"
    user_key = f"ai_user:{client_id}"

    with _DEV_LOCK:
        daily_used = _DEV_DAILY_COUNTERS.get(day_key, 0)
        if count_toward_daily and daily_used >= cfg.daily_ai_request_limit:
            raise RateLimitExceededError(
                "Daily free AI quota has been reached. Try a Local model, bring your own API key, or use the manual SQL playground.",
                retry_after=3600,
                is_daily_quota=True,
            )

        count, expires_at = _DEV_WINDOW_COUNTERS.get(user_key, (0, now + cfg.ai_rate_limit_window_seconds))
        if now >= expires_at:
            count = 0
            expires_at = now + cfg.ai_rate_limit_window_seconds

        if count >= cfg.ai_rate_limit_requests:
            retry_after = int(max(1, expires_at - now))
            raise RateLimitExceededError(
                f"AI rate limit exceeded ({cfg.ai_rate_limit_requests} requests per {cfg.ai_rate_limit_window_seconds}s). Please wait {retry_after}s.",
                retry_after=retry_after,
            )

        _DEV_WINDOW_COUNTERS[user_key] = (count + 1, expires_at)
        if count_toward_daily:
            _DEV_DAILY_COUNTERS[day_key] = daily_used + 1
            new_daily = daily_used + 1
        else:
            new_daily = daily_used

    return QuotaCheckResult(
        allowed=True,
        daily_used=new_daily,
        daily_remaining=max(0, cfg.daily_ai_request_limit - new_daily),
        backend="local-dev-memory",
    )


def _dev_consume_sql(client_id: str, cfg: Settings) -> None:
    now = time.monotonic()
    user_key = f"sql_user:{client_id}"
    with _DEV_LOCK:
        count, expires_at = _DEV_WINDOW_COUNTERS.get(user_key, (0, now + cfg.sql_rate_limit_window_seconds))
        if now >= expires_at:
            count = 0
            expires_at = now + cfg.sql_rate_limit_window_seconds
        if count >= cfg.sql_rate_limit_requests:
            retry_after = int(max(1, expires_at - now))
            raise RateLimitExceededError(
                f"SQL execution rate limit exceeded ({cfg.sql_rate_limit_requests} requests per {cfg.sql_rate_limit_window_seconds}s). Please wait {retry_after}s.",
                retry_after=retry_after,
            )
        _DEV_WINDOW_COUNTERS[user_key] = (count + 1, expires_at)


async def consume_ai_quota(
    client_id: str,
    cfg: Settings | None = None,
    count_toward_daily: bool = True,
) -> QuotaCheckResult:
    """Atomically check and consume one AI request against per-user and optional daily quotas."""
    active_cfg = cfg or settings

    if not _upstash_configured(active_cfg):
        if active_cfg.is_production:
            raise RateLimiterUnavailableError(
                "Persistent rate limiting (Upstash Redis) is not configured in production."
            )
        return _dev_consume_ai(
            client_id, active_cfg, count_toward_daily=count_toward_daily
        )

    day_str = _utc_day_key()
    user_key = f"qp:rl:ai:user:{client_id}"
    daily_key = f"qp:rl:ai:daily:{day_str}"

    if not count_toward_daily:
        # User supplied own API key or local model: enforce per-user window limit only
        result = await _upstash_command(
            active_cfg,
            [
                "EVAL",
                _SQL_QUOTA_LUA,
                1,
                user_key,
                active_cfg.ai_rate_limit_requests,
                active_cfg.ai_rate_limit_window_seconds,
            ],
        )
        if not isinstance(result, list) or len(result) < 4:
            raise RateLimiterUnavailableError("Unexpected response from rate limiter.")
        allowed = int(result[0]) == 1
        ttl = int(result[2]) if result[2] is not None and int(result[2]) > 0 else 60
        if not allowed:
            raise RateLimitExceededError(
                f"AI rate limit exceeded ({active_cfg.ai_rate_limit_requests} requests per {active_cfg.ai_rate_limit_window_seconds}s). Please wait {ttl}s.",
                retry_after=ttl,
            )
        usage = await get_usage_status(active_cfg)
        return QuotaCheckResult(
            allowed=True,
            daily_used=usage.daily_used,
            daily_remaining=usage.daily_remaining,
            backend="upstash-redis",
        )

    result = await _upstash_command(
        active_cfg,
        [
            "EVAL",
            _AI_QUOTA_LUA,
            2,
            user_key,
            daily_key,
            active_cfg.ai_rate_limit_requests,
            active_cfg.ai_rate_limit_window_seconds,
            active_cfg.daily_ai_request_limit,
            86400,
        ],
    )
    if not isinstance(result, list) or len(result) < 5:
        raise RateLimiterUnavailableError("Unexpected response from rate limiter.")

    allowed = int(result[0]) == 1
    reason = str(result[1])
    ttl = int(result[2]) if result[2] is not None and int(result[2]) > 0 else 60
    daily_used = int(result[4])

    if not allowed:
        if reason == "daily_quota_exceeded":
            raise RateLimitExceededError(
                "Daily free AI quota has been reached. You can continue using the validated manual SQL playground.",
                retry_after=ttl,
                is_daily_quota=True,
            )
        raise RateLimitExceededError(
            f"AI rate limit exceeded ({active_cfg.ai_rate_limit_requests} requests per {active_cfg.ai_rate_limit_window_seconds}s). Please wait {ttl}s.",
            retry_after=ttl,
        )

    return QuotaCheckResult(
        allowed=True,
        daily_used=daily_used,
        daily_remaining=max(0, active_cfg.daily_ai_request_limit - daily_used),
        backend="upstash-redis",
    )


async def consume_sql_quota(
    client_id: str, cfg: Settings | None = None
) -> None:
    """Atomically check and consume one SQL execution request against per-user limits."""
    active_cfg = cfg or settings

    if not _upstash_configured(active_cfg):
        if active_cfg.is_production:
            raise RateLimiterUnavailableError(
                "Persistent rate limiting (Upstash Redis) is not configured in production."
            )
        _dev_consume_sql(client_id, active_cfg)
        return

    user_key = f"qp:rl:sql:user:{client_id}"
    result = await _upstash_command(
        active_cfg,
        [
            "EVAL",
            _SQL_QUOTA_LUA,
            1,
            user_key,
            active_cfg.sql_rate_limit_requests,
            active_cfg.sql_rate_limit_window_seconds,
        ],
    )
    if not isinstance(result, list) or len(result) < 4:
        raise RateLimiterUnavailableError("Unexpected response from rate limiter.")

    allowed = int(result[0]) == 1
    ttl = int(result[2]) if result[2] is not None and int(result[2]) > 0 else 60
    if not allowed:
        raise RateLimitExceededError(
            f"SQL execution rate limit exceeded ({active_cfg.sql_rate_limit_requests} requests per {active_cfg.sql_rate_limit_window_seconds}s). Please wait {ttl}s.",
            retry_after=ttl,
        )


async def get_usage_status(cfg: Settings | None = None) -> UsageStatus:
    """Read current usage configuration without imposing AI quota limits."""
    active_cfg = cfg or settings
    ai_configured = bool(active_cfg.gemini_api_key and active_cfg.gemini_model)
    backend = (
        "upstash-redis"
        if _upstash_configured(active_cfg)
        else ("unconfigured" if active_cfg.is_production else "local-dev-memory")
    )

    return UsageStatus(
        daily_limit=0,
        daily_used=0,
        daily_remaining=0,
        user_ai_limit=0,
        user_ai_window_seconds=0,
        user_sql_limit=active_cfg.sql_rate_limit_requests,
        user_sql_window_seconds=active_cfg.sql_rate_limit_window_seconds,
        rate_limiter_backend=backend,
        ai_available=ai_configured,
    )
