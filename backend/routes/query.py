"""AI SQL generation, SQL validation, read-only execution, and SQL explanation routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, status

from config import Settings
from database import (
    DatabaseError,
    DatabaseUnavailableError,
    QueryAuthorizationError,
    QueryTimeoutError,
)
from routes.dependencies import get_settings, require_internal_api_key
from schemas import (
    ExecuteRequest,
    ExecuteResponse,
    ExplainRequest,
    ExplainResponse,
    GenerateRequest,
    GenerateResponse,
    LocalModelsResponse,
    SummarizeRequest,
    SummarizeResponse,
    ValidateRequest,
    ValidationResult,
)
from services.llm_service import (
    LLMAuthenticationError,
    LLMNotConfiguredError,
    LLMQuotaExceededError,
    LLMResponseError,
    LLMTimeoutError,
    LLMUnavailableError,
    discover_local_models,
)
from services.query_executor import (
    ResponseSizeExceededError,
    SQLValidationFailedError,
    revalidate_and_execute,
)
from services.rate_limiter import (
    RateLimiterUnavailableError,
    RateLimitExceededError,
    consume_sql_quota,
    get_client_identifier,
)
from services.sql_generator import (
    explain_sql_query,
    generate_sql_for_question,
    summarize_query_results,
)
from services.sql_validator import validate_sql

router = APIRouter(
    prefix="/api",
    tags=["SQL Copilot"],
    dependencies=[Depends(require_internal_api_key)],
)


def _raise_for_llm_or_rate_error(exc: Exception) -> None:
    if isinstance(exc, RateLimitExceededError):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(exc),
            headers={"Retry-After": str(exc.retry_after)},
        ) from exc
    if isinstance(exc, RateLimiterUnavailableError):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    if isinstance(exc, LLMNotConfiguredError):
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    if isinstance(exc, LLMAuthenticationError):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
    if isinstance(exc, LLMQuotaExceededError):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(exc),
        ) from exc
    if isinstance(exc, LLMTimeoutError):
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=str(exc),
        ) from exc
    if isinstance(exc, (LLMUnavailableError, LLMResponseError)):
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc


@router.get("/local-models", response_model=LocalModelsResponse)
async def list_local_models(
    base_url: str | None = None,
    cfg: Settings = Depends(get_settings),
) -> LocalModelsResponse:
    """Probe local Ollama / LM Studio server in development mode."""
    available, endpoint, models, message = await discover_local_models(
        requested_base_url=base_url,
        cfg=cfg,
    )
    return LocalModelsResponse(
        available=available,
        endpoint=endpoint,
        models=models,
        message=message,
    )


@router.post("/generate", response_model=GenerateResponse)
async def generate_sql(
    payload: GenerateRequest,
    request: Request,
    cfg: Settings = Depends(get_settings),
) -> GenerateResponse:
    """Convert a natural language question into validated read-only SQL."""
    client_id = get_client_identifier(request, cfg)
    try:
        return await generate_sql_for_question(
            question=payload.question,
            client_id=client_id,
            provider=payload.provider,
            model_override=payload.model,
            api_key_override=payload.api_key,
            local_base_url=payload.local_base_url,
            conversation_history=payload.conversation_history,
            csv_dataset=payload.csv_dataset,
            cfg=cfg,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except DatabaseUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except (
        RateLimitExceededError,
        RateLimiterUnavailableError,
        LLMNotConfiguredError,
        LLMAuthenticationError,
        LLMQuotaExceededError,
        LLMTimeoutError,
        LLMUnavailableError,
        LLMResponseError,
    ) as exc:
        _raise_for_llm_or_rate_error(exc)


@router.post("/summarize", response_model=SummarizeResponse)
async def summarize_results(
    payload: SummarizeRequest,
    cfg: Settings = Depends(get_settings),
) -> SummarizeResponse:
    """Generate concise AI insights from actual returned query result rows."""
    try:
        return await summarize_query_results(
            question=payload.question,
            sql_query=payload.sql_query,
            columns=payload.columns,
            rows=payload.rows,
            row_count=payload.row_count,
            provider=payload.provider,
            model_override=payload.model,
            api_key_override=payload.api_key,
            local_base_url=payload.local_base_url,
            cfg=cfg,
        )
    except (
        RateLimitExceededError,
        RateLimiterUnavailableError,
        LLMNotConfiguredError,
        LLMAuthenticationError,
        LLMQuotaExceededError,
        LLMTimeoutError,
        LLMUnavailableError,
        LLMResponseError,
    ) as exc:
        _raise_for_llm_or_rate_error(exc)


@router.post("/validate", response_model=ValidationResult)
async def validate_query(
    payload: ValidateRequest,
    cfg: Settings = Depends(get_settings),
) -> ValidationResult:
    """Validate SQL using SQLGlot AST inspection without executing it."""
    return validate_sql(payload.sql_query, cfg, custom_schema=payload.csv_dataset)


@router.post("/execute", response_model=ExecuteResponse)
async def execute_query(
    payload: ExecuteRequest,
    request: Request,
    cfg: Settings = Depends(get_settings),
) -> ExecuteResponse:
    """Revalidate and execute a read-only SQL query against the active database."""
    client_id = get_client_identifier(request, cfg)
    try:
        await consume_sql_quota(client_id, cfg)
        return revalidate_and_execute(
            payload.sql_query, cfg, csv_dataset=payload.csv_dataset
        )
    except RateLimitExceededError as exc:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=str(exc),
            headers={"Retry-After": str(exc.retry_after)},
        ) from exc
    except RateLimiterUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except SQLValidationFailedError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except ResponseSizeExceededError as exc:
        raise HTTPException(
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
            detail=str(exc),
        ) from exc
    except QueryAuthorizationError as exc:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(exc),
        ) from exc
    except QueryTimeoutError as exc:
        raise HTTPException(
            status_code=status.HTTP_504_GATEWAY_TIMEOUT,
            detail=str(exc),
        ) from exc
    except DatabaseUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except DatabaseError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc


@router.post("/explain", response_model=ExplainResponse)
async def explain_query(
    payload: ExplainRequest,
    request: Request,
    cfg: Settings = Depends(get_settings),
) -> ExplainResponse:
    """Generate a plain-English explanation for a validated read-only SQL query."""
    client_id = get_client_identifier(request, cfg)
    try:
        explained, _ = await explain_sql_query(
            sql_query=payload.sql_query,
            client_id=client_id,
            provider=payload.provider,
            model_override=payload.model,
            api_key_override=payload.api_key,
            local_base_url=payload.local_base_url,
            csv_dataset=payload.csv_dataset,
            cfg=cfg,
        )
        return explained
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
    except DatabaseUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except (
        RateLimitExceededError,
        RateLimiterUnavailableError,
        LLMNotConfiguredError,
        LLMAuthenticationError,
        LLMQuotaExceededError,
        LLMTimeoutError,
        LLMUnavailableError,
        LLMResponseError,
    ) as exc:
        _raise_for_llm_or_rate_error(exc)


@router.post("/summarize", response_model=SummarizeResponse)
async def summarize_results(
    payload: SummarizeRequest,
    cfg: Settings = Depends(get_settings),
) -> SummarizeResponse:
    """Generate concise AI insights from actual returned query result rows."""
    try:
        return await summarize_query_results(
            question=payload.question,
            sql_query=payload.sql_query,
            columns=payload.columns,
            rows=payload.rows,
            row_count=payload.row_count,
            provider=payload.provider,
            model_override=payload.model,
            api_key_override=payload.api_key,
            local_base_url=payload.local_base_url,
            cfg=cfg,
        )
    except (
        RateLimitExceededError,
        RateLimiterUnavailableError,
        LLMNotConfiguredError,
        LLMAuthenticationError,
        LLMQuotaExceededError,
        LLMTimeoutError,
        LLMUnavailableError,
        LLMResponseError,
    ) as exc:
        _raise_for_llm_or_rate_error(exc)
