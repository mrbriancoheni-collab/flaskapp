# app/services/ai_client.py
"""
Unified AI client — OpenAI (ChatGPT) primary, Anthropic (Claude) fallback.

Usage
-----
from app.services.ai_client import generate_text, generate_json

# Returns parsed dict (JSON mode)
result = generate_json(system_prompt, user_prompt)

# Returns raw string
text = generate_text(system_prompt, user_prompt)

Provider selection
------------------
- Uses OpenAI if OPENAI_API_KEY is set in env/config.
- Falls back to Anthropic if ANTHROPIC_API_KEY is set.
- Raises RuntimeError if neither key is available.
"""
from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict, Optional

log = logging.getLogger(__name__)

# Default models
ANTHROPIC_MODEL = "claude-sonnet-4-6"
OPENAI_MODEL_DEFAULT = "gpt-4o-mini"


def _get_anthropic_key() -> Optional[str]:
    try:
        from flask import current_app
        key = current_app.config.get("ANTHROPIC_API_KEY") or os.getenv("ANTHROPIC_API_KEY")
    except RuntimeError:
        key = os.getenv("ANTHROPIC_API_KEY")
    return (key or "").strip() or None


def _get_openai_key() -> Optional[str]:
    try:
        from flask import current_app
        key = current_app.config.get("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY")
    except RuntimeError:
        key = os.getenv("OPENAI_API_KEY")
    return (key or "").strip() or None


def _call_anthropic(
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 2000,
    temperature: float = 0.3,
    json_mode: bool = False,
    feature: str = "general",
) -> str:
    """Call Anthropic Claude with prompt caching on the system prompt."""
    import anthropic

    api_key = _get_anthropic_key()
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY not configured")

    client = anthropic.Anthropic(api_key=api_key)

    # Append JSON instruction to user prompt when needed
    full_user = user_prompt
    if json_mode:
        full_user = user_prompt.rstrip() + "\n\nRespond ONLY with valid JSON — no markdown, no explanation."

    response = client.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=max_tokens,
        system=[
            {
                "type": "text",
                "text": system_prompt,
                "cache_control": {"type": "ephemeral"},  # prompt caching
            }
        ],
        messages=[{"role": "user", "content": full_user}],
    )

    text = response.content[0].text

    # Log token usage (best-effort, never raises)
    try:
        from app.services.ai_usage_tracker import log_usage
        usage = getattr(response, "usage", None)
        log_usage(
            feature=feature,
            model=ANTHROPIC_MODEL,
            input_tokens=getattr(usage, "input_tokens", 0) if usage else 0,
            output_tokens=getattr(usage, "output_tokens", 0) if usage else 0,
            prompt_snippet=user_prompt[:200],
        )
    except Exception:
        pass

    return text


def _call_openai(
    system_prompt: str,
    user_prompt: str,
    model: str = OPENAI_MODEL_DEFAULT,
    max_tokens: int = 2000,
    temperature: float = 0.3,
    json_mode: bool = False,
    feature: str = "general",
) -> str:
    """Call OpenAI (fallback)."""
    from openai import OpenAI

    api_key = _get_openai_key()
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY not configured")

    client = OpenAI(api_key=api_key)

    kwargs: Dict[str, Any] = dict(
        model=model,
        temperature=temperature,
        max_tokens=max_tokens,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        timeout=30,
    )
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}

    response = client.chat.completions.create(**kwargs)
    text = response.choices[0].message.content or ""

    # Log token usage (best-effort, never raises)
    try:
        from app.services.ai_usage_tracker import log_usage
        usage = getattr(response, "usage", None)
        log_usage(
            feature=feature,
            model=model,
            input_tokens=getattr(usage, "prompt_tokens", 0) if usage else 0,
            output_tokens=getattr(usage, "completion_tokens", 0) if usage else 0,
            prompt_snippet=user_prompt[:200],
        )
    except Exception:
        pass

    return text


def generate_text(
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 2000,
    temperature: float = 0.3,
    prefer_provider: Optional[str] = None,
    feature: str = "general",
) -> str:
    """
    Generate a text response.

    Provider order: OpenAI (ChatGPT) → Anthropic (Claude) → empty string.
    Never raises — returns "" if both providers fail.
    prefer_provider: 'anthropic' | 'openai' | None (auto-select)
    feature: label used for token usage attribution (e.g. 'website_analyzer')
    """
    use_openai = (prefer_provider == "openai") or (
        prefer_provider is None and bool(_get_openai_key())
    )

    if use_openai:
        try:
            result = _call_openai(system_prompt, user_prompt,
                                  max_tokens=max_tokens, temperature=temperature,
                                  feature=feature)
            log.debug("ai_client: OpenAI responded (%d chars)", len(result))
            return result
        except Exception as exc:
            log.warning("OpenAI failed, trying Anthropic fallback: %s", exc)

    if _get_anthropic_key():
        try:
            result = _call_anthropic(system_prompt, user_prompt, max_tokens, temperature,
                                     feature=feature)
            log.debug("ai_client: Anthropic fallback responded (%d chars)", len(result))
            return result
        except Exception as exc:
            log.error("Anthropic fallback also failed: %s", exc)

    log.error("ai_client: both providers unavailable — returning empty string")
    return ""


def generate_json(
    system_prompt: str,
    user_prompt: str,
    max_tokens: int = 2000,
    temperature: float = 0.3,
    prefer_provider: Optional[str] = None,
    feature: str = "general",
) -> Dict[str, Any]:
    """
    Generate a JSON response and parse it.

    Provider order: OpenAI (ChatGPT) → Anthropic (Claude) → {}.
    Never raises — returns {} if both providers fail or response is unparseable.
    feature: label used for token usage attribution
    """
    use_openai = (prefer_provider == "openai") or (
        prefer_provider is None and bool(_get_openai_key())
    )

    raw = ""
    if use_openai:
        try:
            raw = _call_openai(system_prompt, user_prompt,
                               max_tokens=max_tokens, temperature=temperature,
                               json_mode=True, feature=feature)
            log.debug("ai_client: OpenAI responded for JSON request")
        except Exception as exc:
            log.warning("OpenAI failed for JSON, trying Anthropic fallback: %s", exc)
            raw = ""

    if not raw and _get_anthropic_key():
        try:
            raw = _call_anthropic(system_prompt, user_prompt, max_tokens, temperature,
                                  json_mode=True, feature=feature)
            log.debug("ai_client: Anthropic fallback responded for JSON request")
        except Exception as exc:
            log.error("Anthropic fallback also failed for JSON: %s", exc)
            raw = ""

    if not raw:
        log.error("ai_client: both providers unavailable — returning empty dict")
        return {}

    # Strip markdown fences if present
    text = raw.strip()
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()
    if text.endswith("```"):
        text = text[:-3].strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        log.error("ai_client: JSON parse failed: %s — raw: %.200s", exc, text)
        return {}


def active_provider() -> str:
    """Return which provider will be used ('openai' or 'anthropic' or 'none')."""
    if _get_openai_key():
        return "openai"
    if _get_anthropic_key():
        return "anthropic"
    return "none"
