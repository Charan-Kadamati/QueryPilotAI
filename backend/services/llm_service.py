"""Multi-provider LLM client (Gemini, OpenAI/ChatGPT, Anthropic Claude, and Local Ollama/LM Studio) using HTTPX."""

from __future__ import annotations

import json
import re
from typing import Any, TypeVar
from urllib.parse import urlparse

import httpx
from pydantic import BaseModel, ValidationError

from config import Settings, settings
from schemas import LLMProvider

TModel = TypeVar("TModel", bound=BaseModel)

GEMINI_API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
OPENAI_API_URL = "https://api.openai.com/v1/chat/completions"
ANTHROPIC_API_URL = "https://api.anthropic.com/v1/messages"
LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1"})


class LLMError(Exception):
    """Base error for LLM integration failures."""


class LLMNotConfiguredError(LLMError):
    """Raised when provider API key, model, or local endpoint is missing or invalid."""


class LLMAuthenticationError(LLMError):
    """Raised when the provider API key is rejected."""


class LLMQuotaExceededError(LLMError):
    """Raised when the provider API quota or rate limit is exhausted."""


class LLMTimeoutError(LLMError):
    """Raised when the LLM provider fails to respond within the timeout."""


class LLMUnavailableError(LLMError):
    """Raised when the LLM provider or model is unreachable or unavailable."""


class LLMResponseError(LLMError):
    """Raised when the LLM returns invalid or malformed structured output."""


def _strip_code_fences(raw_text: str) -> str:
    cleaned = raw_text.strip()
    match = re.match(
        r"^```(?:json)?\s*(.*?)\s*```$",
        cleaned,
        flags=re.DOTALL | re.IGNORECASE,
    )
    if match:
        return match.group(1).strip()
    # Fallback: extract first top-level JSON object if local models wrap prose around JSON
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end > start:
        return cleaned[start : end + 1]
    return cleaned


def _provider_label(provider: LLMProvider) -> str:
    return {
        "gemini": "Google Gemini",
        "openai": "OpenAI ChatGPT",
        "anthropic": "Anthropic Claude",
        "local": "Local Model",
    }[provider]


def _resolve_local_url(
    requested_base_url: str | None, cfg: Settings
) -> str:
    if cfg.is_production:
        if requested_base_url:
            raise LLMNotConfiguredError(
                "Custom local model URLs are disabled on the hosted deployment. Use Gemini, Claude, or ChatGPT with your API key, or run QueryPilot AI locally for Ollama/LM Studio."
            )
        if not cfg.local_llm_base_url:
            raise LLMNotConfiguredError(
                "Local models are only available when running QueryPilot AI locally (e.g., Ollama at http://127.0.0.1:11434/v1). Select Gemini, Claude, or ChatGPT on the hosted site."
            )
        base_url = cfg.local_llm_base_url
    else:
        base_url = (requested_base_url or cfg.local_llm_base_url or "").strip().rstrip("/")
        if not base_url:
            raise LLMNotConfiguredError(
                "Local model URL is not configured. Start Ollama or set LOCAL_LLM_BASE_URL (e.g., http://127.0.0.1:11434/v1)."
            )
        parsed = urlparse(base_url)
        if parsed.scheme not in {"http", "https"} or (parsed.hostname or "").lower() not in LOOPBACK_HOSTS:
            raise LLMNotConfiguredError(
                "For security, custom local model URLs must target localhost or 127.0.0.1."
            )

    if base_url.endswith("/chat/completions"):
        return base_url
    return f"{base_url}/chat/completions"


def resolve_provider_credentials(
    *,
    provider: LLMProvider,
    model_override: str | None,
    api_key_override: str | None,
    local_base_url: str | None,
    cfg: Settings,
) -> tuple[str, str, bool, str | None]:
    """Resolve (effective_model, effective_key, uses_server_key, local_chat_url) safely."""
    if provider == "gemini":
        effective_model = model_override or cfg.gemini_model
        if not effective_model:
            raise LLMNotConfiguredError("GEMINI_MODEL is not configured.")
        if api_key_override:
            return effective_model, api_key_override, False, None
        if cfg.gemini_api_key:
            return effective_model, cfg.gemini_api_key, True, None
        raise LLMNotConfiguredError(
            "No Gemini API key configured. Enter a Gemini API key in Model Settings, switch to a Local model (Ollama), or use the Manual SQL Playground."
        )

    if provider == "openai":
        effective_model = model_override or cfg.openai_model
        if api_key_override:
            return effective_model, api_key_override, False, None
        if cfg.openai_api_key:
            return effective_model, cfg.openai_api_key, True, None
        raise LLMNotConfiguredError(
            "OpenAI API key required. Enter your OpenAI API key in Model Settings to use ChatGPT models."
        )

    if provider == "anthropic":
        effective_model = model_override or cfg.anthropic_model
        if api_key_override:
            return effective_model, api_key_override, False, None
        if cfg.anthropic_api_key:
            return effective_model, cfg.anthropic_api_key, True, None
        raise LLMNotConfiguredError(
            "Anthropic API key required. Enter your Claude API key in Model Settings to use Claude models."
        )

    # provider == "local"
    effective_model = model_override or cfg.local_llm_model
    local_url = _resolve_local_url(local_base_url, cfg)
    return effective_model, api_key_override or "", False, local_url


def _handle_http_error(
    provider: LLMProvider, model: str, status_code: int
) -> None:
    label = _provider_label(provider)
    if status_code in {401, 403}:
        raise LLMAuthenticationError(
            f"{label} API key was rejected. Check your API key and try again."
        )
    if status_code == 404:
        raise LLMUnavailableError(
            f"Configured {label} model '{model}' was not found or is unavailable."
        )
    if status_code == 429:
        raise LLMQuotaExceededError(
            f"{label} quota or rate limit was exceeded. Try another provider, a local model, or the Manual SQL Playground."
        )
    if status_code >= 500:
        raise LLMUnavailableError(
            f"{label} service is temporarily unavailable."
        )
    if status_code >= 400:
        raise LLMResponseError(
            f"{label} rejected the request (HTTP {status_code})."
        )


def _schema_json_instruction(response_schema: dict[str, Any]) -> str:
    props = response_schema.get("properties", {})
    keys = ", ".join(props.keys())
    return (
        "\n\nOUTPUT FORMAT REQUIREMENT:\n"
        f"Respond ONLY with a valid raw JSON object containing these keys: {keys}.\n"
        "Do not include markdown code fences or extra commentary outside the JSON object."
    )


async def call_llm_structured(
    *,
    provider: LLMProvider = "gemini",
    model_override: str | None = None,
    api_key_override: str | None = None,
    local_base_url: str | None = None,
    system_prompt: str,
    user_prompt: str,
    response_schema: dict[str, Any],
    output_model: type[TModel],
    cfg: Settings | None = None,
) -> tuple[TModel, str]:
    """Call the selected LLM provider with structured JSON enforcement and validate via Pydantic."""
    active_cfg = cfg or settings
    model, api_key, _, local_url = resolve_provider_credentials(
        provider=provider,
        model_override=model_override,
        api_key_override=api_key_override,
        local_base_url=local_base_url,
        cfg=active_cfg,
    )
    label = _provider_label(provider)

    request_timeout = (
        max(active_cfg.llm_timeout_seconds, 90.0)
        if provider == "local"
        else active_cfg.llm_timeout_seconds
    )

    try:
        async with httpx.AsyncClient(timeout=request_timeout) as client:
            if provider == "gemini":
                url = f"{GEMINI_API_BASE}/{model}:generateContent"
                headers = {
                    "Content-Type": "application/json",
                    "x-goog-api-key": api_key,
                }
                payload: dict[str, Any] = {
                    "systemInstruction": {"parts": [{"text": system_prompt}]},
                    "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                    "generationConfig": {
                        "temperature": 0.1,
                        "maxOutputTokens": active_cfg.llm_max_output_tokens,
                        "responseMimeType": "application/json",
                        "responseSchema": response_schema,
                    },
                }
                response = await client.post(url, headers=headers, json=payload)

            elif provider == "anthropic":
                headers = {
                    "Content-Type": "application/json",
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                }
                payload = {
                    "model": model,
                    "max_tokens": active_cfg.llm_max_output_tokens,
                    "temperature": 0.1,
                    "system": system_prompt + _schema_json_instruction(response_schema),
                    "messages": [{"role": "user", "content": user_prompt}],
                }
                response = await client.post(ANTHROPIC_API_URL, headers=headers, json=payload)

            else:
                # OpenAI or Local OpenAI-compatible server (Ollama, LM Studio, vLLM)
                target_url = OPENAI_API_URL if provider == "openai" else str(local_url)
                headers = {"Content-Type": "application/json"}
                if api_key:
                    headers["Authorization"] = f"Bearer {api_key}"
                payload = {
                    "model": model,
                    "temperature": 0.1,
                    "max_tokens": active_cfg.llm_max_output_tokens,
                    "response_format": {"type": "json_object"},
                    "messages": [
                        {
                            "role": "system",
                            "content": system_prompt + _schema_json_instruction(response_schema),
                        },
                        {"role": "user", "content": user_prompt},
                    ],
                }
                response = await client.post(target_url, headers=headers, json=payload)
                # Some local servers do not support response_format=json_object
                if provider == "local" and response.status_code == 400:
                    payload.pop("response_format", None)
                    response = await client.post(target_url, headers=headers, json=payload)

    except httpx.TimeoutException as exc:
        raise LLMTimeoutError(
            f"{label} request timed out. Please try again."
        ) from exc
    except httpx.RequestError as exc:
        if provider == "local":
            raise LLMUnavailableError(
                "Could not connect to your local LLM server. Make sure Ollama or LM Studio is running (e.g., `ollama serve`)."
            ) from exc
        raise LLMUnavailableError(
            f"Unable to reach the {label} service."
        ) from exc

    if response.status_code >= 400:
        _handle_http_error(provider, model, response.status_code)

    try:
        body = response.json()
        if provider == "gemini":
            candidates = body.get("candidates") or []
            if not candidates:
                raise LLMResponseError("Gemini returned no candidates.")
            parts = candidates[0].get("content", {}).get("parts") or []
            if not parts or "text" not in parts[0]:
                raise LLMResponseError("Gemini returned an empty response payload.")
            raw_text = parts[0]["text"]
        elif provider == "anthropic":
            content_blocks = body.get("content") or []
            text_blocks = [
                block.get("text", "")
                for block in content_blocks
                if isinstance(block, dict) and block.get("type") == "text"
            ]
            raw_text = "\n".join(text_blocks).strip()
            if not raw_text:
                raise LLMResponseError("Claude returned an empty response payload.")
        else:
            choices = body.get("choices") or []
            if not choices:
                raise LLMResponseError(f"{label} returned no choices.")
            raw_text = (choices[0].get("message") or {}).get("content") or ""
            if not raw_text:
                raise LLMResponseError(f"{label} returned an empty response payload.")

        cleaned_json = _strip_code_fences(raw_text)
        parsed_json = json.loads(cleaned_json)
        return output_model.model_validate(parsed_json), model
    except (ValueError, KeyError, IndexError, TypeError, ValidationError) as exc:
        raise LLMResponseError(
            f"{label} returned an invalid structured JSON response."
        ) from exc


# Backwards-compatible wrapper for callers/tests referencing call_gemini_structured
async def call_gemini_structured(
    *,
    system_prompt: str,
    user_prompt: str,
    response_schema: dict[str, Any],
    output_model: type[TModel],
    cfg: Settings | None = None,
) -> TModel:
    model_obj, _ = await call_llm_structured(
        provider="gemini",
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_schema=response_schema,
        output_model=output_model,
        cfg=cfg,
    )
    return model_obj


async def discover_local_models(
    requested_base_url: str | None = None,
    cfg: Settings | None = None,
) -> tuple[bool, str | None, list[str], str]:
    """Probe local Ollama / LM Studio OpenAI-compatible endpoints in development mode."""
    active_cfg = cfg or settings
    if active_cfg.is_production and not active_cfg.local_llm_base_url:
        return (
            False,
            None,
            [],
            "Local model discovery is disabled on hosted production.",
        )

    candidates: list[str] = []
    if requested_base_url:
        parsed = urlparse(requested_base_url.strip().rstrip("/"))
        if parsed.scheme not in {"http", "https"} or (parsed.hostname or "").lower() not in LOOPBACK_HOSTS:
            return (
                False,
                None,
                [],
                "Custom local model URLs must target localhost or 127.0.0.1.",
            )
        candidates.append(requested_base_url.strip().rstrip("/"))
    else:
        if active_cfg.local_llm_base_url:
            candidates.append(active_cfg.local_llm_base_url)
        for fallback in ("http://127.0.0.1:11434/v1", "http://127.0.0.1:1234/v1"):
            if fallback not in candidates:
                candidates.append(fallback)

    async with httpx.AsyncClient(timeout=1.5) as client:
        for base in candidates:
            models_url = base if base.endswith("/models") else f"{base}/models"
            try:
                resp = await client.get(models_url)
                if resp.status_code == 200:
                    payload = resp.json()
                    items = payload.get("data") or []
                    model_ids = [
                        str(item.get("id"))
                        for item in items
                        if isinstance(item, dict) and item.get("id")
                    ]
                    msg = (
                        f"Connected to {base} ({len(model_ids)} model(s) found)."
                        if model_ids
                        else f"Connected to {base}, but no models are loaded yet."
                    )
                    return True, base, model_ids, msg
            except (httpx.HTTPError, ValueError):
                continue

    return (
        False,
        None,
        [],
        "No local LLM server is running on 127.0.0.1:11434 (Ollama) or 127.0.0.1:1234 (LM Studio). Start Ollama or switch to Gemini, Claude, or ChatGPT.",
    )
