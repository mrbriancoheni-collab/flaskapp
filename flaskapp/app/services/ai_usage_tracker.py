# app/services/ai_usage_tracker.py
"""
Lightweight AI token usage tracker.

Usage in any service:
    from app.services.ai_usage_tracker import log_usage, check_budget

Logging is best-effort — it never raises and never blocks.
Budget checking raises BudgetExceededError when enforcement is on.
"""
from __future__ import annotations

import logging
from datetime import datetime, date
from typing import Optional

log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Cost table: USD per 1 000 000 tokens
# ---------------------------------------------------------------------------
_COSTS: dict[str, dict[str, float]] = {
    # Anthropic
    "claude-haiku-5-5":  {"input": 0.80,   "output": 4.00},
    "claude-haiku-3-5":  {"input": 0.80,   "output": 4.00},
    "claude-sonnet-4-6": {"input": 3.00,   "output": 15.00},
    "claude-sonnet-3-7": {"input": 3.00,   "output": 15.00},
    "claude-opus-5-6":   {"input": 15.00,  "output": 75.00},
    # OpenAI
    "gpt-4o-mini":       {"input": 0.15,   "output": 0.60},
    "gpt-4o":            {"input": 5.00,   "output": 15.00},
    "gpt-3.5-turbo":     {"input": 0.50,   "output": 1.50},
}
_DEFAULT_COST = {"input": 3.00, "output": 15.00}  # conservative fallback


def _cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    rates = _COSTS.get(model, _DEFAULT_COST)
    return (input_tokens * rates["input"] + output_tokens * rates["output"]) / 1_000_000


class BudgetExceededError(Exception):
    """Raised when an account has exhausted its monthly AI budget."""
    pass


def _detect_provider(model: str) -> str:
    if model.startswith("claude"):
        return "anthropic"
    if model.startswith("gpt") or model.startswith("o1") or model.startswith("o3"):
        return "openai"
    return "unknown"


def log_usage(
    *,
    feature: str = "general",
    model: str = "",
    input_tokens: int = 0,
    output_tokens: int = 0,
    account_id: Optional[int] = None,
    user_id: Optional[int] = None,
    prompt_snippet: Optional[str] = None,
) -> None:
    """
    Persist one AI call log entry.  Best-effort — silently ignores failures.
    Auto-fills account_id / user_id from Flask g when not provided.
    """
    try:
        # Try to fill from Flask request context
        if account_id is None or user_id is None:
            try:
                from flask import g
                user = getattr(g, "user", None)
                if user and account_id is None:
                    account_id = getattr(user, "account_id", None)
                if user and user_id is None:
                    user_id = getattr(user, "id", None)
            except Exception:
                pass

        cost = _cost_usd(model, input_tokens, output_tokens)

        from app import db
        from app.models_ai_usage import AIUsageLog

        entry = AIUsageLog(
            account_id=account_id,
            user_id=user_id,
            feature=feature,
            provider=_detect_provider(model),
            model=model,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            cost_usd=cost,
            prompt_snippet=(prompt_snippet or "")[:200] if prompt_snippet else None,
            created_at=datetime.utcnow(),
        )
        db.session.add(entry)
        db.session.commit()
    except Exception as exc:
        log.debug("ai_usage_tracker: log_usage silently failed: %s", exc)
        try:
            from app import db
            db.session.rollback()
        except Exception:
            pass


def get_monthly_usage(account_id: int, year: Optional[int] = None, month: Optional[int] = None) -> dict:
    """
    Return token + cost totals for an account in the given calendar month.
    Defaults to the current UTC month.
    """
    today = date.today()
    year  = year  or today.year
    month = month or today.month

    try:
        from sqlalchemy import func, extract
        from app.models_ai_usage import AIUsageLog

        rows = (
            AIUsageLog.query
            .filter(
                AIUsageLog.account_id == account_id,
                extract("year",  AIUsageLog.created_at) == year,
                extract("month", AIUsageLog.created_at) == month,
            )
            .with_entities(
                func.sum(AIUsageLog.input_tokens).label("input_total"),
                func.sum(AIUsageLog.output_tokens).label("output_total"),
                func.sum(AIUsageLog.cost_usd).label("cost_total"),
                func.count(AIUsageLog.id).label("call_count"),
            )
            .one()
        )
        return {
            "input_tokens":  int(rows.input_total  or 0),
            "output_tokens": int(rows.output_total or 0),
            "cost_usd":      float(rows.cost_total or 0.0),
            "call_count":    int(rows.call_count   or 0),
        }
    except Exception:
        return {"input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0, "call_count": 0}


def _get_budget(plan: str):
    """Return AIBudgetConfig for a plan, or None."""
    try:
        from app.models_ai_usage import AIBudgetConfig
        return AIBudgetConfig.query.filter_by(plan=plan).first()
    except Exception:
        return None


def check_budget(account_id: int, plan: str = "ai_only") -> None:
    """
    Raise BudgetExceededError if the account has exceeded its monthly limit
    AND enforcement is enabled for the plan.  No-ops gracefully on DB errors.
    """
    try:
        budget = _get_budget(plan)
        if not budget or not budget.enforce:
            return

        usage = get_monthly_usage(account_id)

        if budget.monthly_cost_limit_usd > 0 and usage["cost_usd"] >= budget.monthly_cost_limit_usd:
            raise BudgetExceededError(
                f"Monthly AI budget exceeded for plan '{plan}' "
                f"(${usage['cost_usd']:.2f} of ${budget.monthly_cost_limit_usd:.2f})"
            )
        if budget.monthly_input_tokens > 0 and usage["input_tokens"] >= budget.monthly_input_tokens:
            raise BudgetExceededError(
                f"Monthly input token budget exceeded for plan '{plan}' "
                f"({usage['input_tokens']:,} of {budget.monthly_input_tokens:,})"
            )
        if budget.monthly_output_tokens > 0 and usage["output_tokens"] >= budget.monthly_output_tokens:
            raise BudgetExceededError(
                f"Monthly output token budget exceeded for plan '{plan}' "
                f"({usage['output_tokens']:,} of {budget.monthly_output_tokens:,})"
            )
    except BudgetExceededError:
        raise
    except Exception:
        pass  # never block an AI call due to tracker errors


def get_plan_model(plan: str, default_model: str) -> str:
    """
    Return the preferred model for a plan, or default_model if none set.
    """
    try:
        budget = _get_budget(plan)
        if budget and budget.preferred_model:
            return budget.preferred_model
    except Exception:
        pass
    return default_model


def get_plan_max_tokens(plan: str, default_max: int) -> int:
    """
    Return the per-call max_tokens cap for a plan, or default_max if none set.
    """
    try:
        budget = _get_budget(plan)
        if budget and budget.max_tokens_per_call > 0:
            return min(default_max, budget.max_tokens_per_call)
    except Exception:
        pass
    return default_max


def seed_default_budgets() -> None:
    """
    Insert default AIBudgetConfig rows if they don't exist yet.
    Call once from app factory / migration.
    """
    try:
        from app import db
        from app.models_ai_usage import AIBudgetConfig

        defaults = [
            dict(plan="free",        monthly_input_tokens=50_000,    monthly_output_tokens=20_000,   monthly_cost_limit_usd=0.10, enforce=False, preferred_model="claude-haiku-5-5",  max_tokens_per_call=500),
            dict(plan="ai_only",     monthly_input_tokens=1_000_000, monthly_output_tokens=250_000,  monthly_cost_limit_usd=3.00, enforce=False, preferred_model="claude-haiku-5-5",  max_tokens_per_call=1500),
            dict(plan="ai_creative", monthly_input_tokens=1_000_000, monthly_output_tokens=250_000,  monthly_cost_limit_usd=4.50, enforce=False, preferred_model="claude-haiku-5-5",  max_tokens_per_call=1500),
            dict(plan="ai_human",    monthly_input_tokens=3_000_000, monthly_output_tokens=750_000,  monthly_cost_limit_usd=8.00, enforce=False, preferred_model="claude-sonnet-4-6", max_tokens_per_call=2000),
        ]
        for d in defaults:
            if not AIBudgetConfig.query.filter_by(plan=d["plan"]).first():
                db.session.add(AIBudgetConfig(**d))
        db.session.commit()
    except Exception as exc:
        log.debug("seed_default_budgets failed: %s", exc)
        try:
            from app import db
            db.session.rollback()
        except Exception:
            pass
