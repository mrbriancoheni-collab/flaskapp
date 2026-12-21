# app/models_ai_usage.py
"""
AI token usage tracking and per-plan budget configuration.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import String, Integer, Float, DateTime, BigInteger, Text
from sqlalchemy.sql import func

from app import db


class AIUsageLog(db.Model):
    """One row per AI API call."""
    __tablename__ = "ai_usage_logs"

    id            = db.Column(BigInteger, primary_key=True)
    created_at    = db.Column(DateTime, nullable=False, default=datetime.utcnow, index=True)

    # Who made the call (nullable – background tasks may have no user)
    account_id    = db.Column(Integer, db.ForeignKey("accounts.id", ondelete="SET NULL"), nullable=True, index=True)
    user_id       = db.Column(Integer, db.ForeignKey("users.id",    ondelete="SET NULL"), nullable=True, index=True)

    # What called the AI
    feature       = db.Column(String(80),  nullable=False, default="general", index=True)

    # Provider / model
    provider      = db.Column(String(32),  nullable=False, default="anthropic")
    model         = db.Column(String(80),  nullable=False, default="")

    # Token counts
    input_tokens  = db.Column(Integer, nullable=False, default=0)
    output_tokens = db.Column(Integer, nullable=False, default=0)

    # Estimated cost (USD), computed at log time
    cost_usd      = db.Column(Float, nullable=False, default=0.0)

    # Optional: truncated prompt snippet for debugging
    prompt_snippet = db.Column(Text, nullable=True)

    def __repr__(self):
        return f"<AIUsageLog id={self.id} feature={self.feature} tokens={self.input_tokens}+{self.output_tokens}>"


class AIBudgetConfig(db.Model):
    """
    Per-plan monthly token budget, editable via the admin dashboard.
    One row per plan slug (e.g. 'free', 'ai_only', 'ai_human').
    """
    __tablename__ = "ai_budget_configs"

    id            = db.Column(Integer, primary_key=True)
    plan          = db.Column(String(50), unique=True, nullable=False, index=True)

    # Monthly token limits (0 = unlimited)
    monthly_input_tokens  = db.Column(BigInteger, nullable=False, default=0)
    monthly_output_tokens = db.Column(BigInteger, nullable=False, default=0)

    # Hard cost ceiling per account/month in USD (0 = no cap)
    monthly_cost_limit_usd = db.Column(Float, nullable=False, default=0.0)

    # Preferred model override for this plan ("" = use service default)
    preferred_model = db.Column(String(80), nullable=False, default="")

    # Max tokens per individual call for this plan (0 = service default)
    max_tokens_per_call = db.Column(Integer, nullable=False, default=0)

    # Whether budget enforcement is active
    enforce = db.Column(db.Boolean, nullable=False, default=False)

    updated_at = db.Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<AIBudgetConfig plan={self.plan}>"
