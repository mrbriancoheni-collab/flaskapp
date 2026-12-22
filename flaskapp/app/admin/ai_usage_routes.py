# app/admin/ai_usage_routes.py
"""
Admin dashboard for AI token usage, costs, and per-plan budget controls.
Routes are mounted at /admin/ai-usage by __init__.py.
"""
from __future__ import annotations

import logging
from datetime import datetime, date

from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from sqlalchemy import func, extract, desc

from app.extensions import db
from app.auth.session_helpers import login_required
from app.auth.decorators import require_admin_cloaked as require_admin
from app.models_ai_usage import AIUsageLog, AIBudgetConfig

log = logging.getLogger(__name__)

ai_usage_bp = Blueprint(
    "ai_usage_bp", __name__,
    url_prefix="/admin/ai-usage",
    template_folder="templates",
)


def _month_range(year: int, month: int):
    """Return (year, month) tuple, used in queries."""
    return year, month


def _top_accounts_this_month(year: int, month: int, limit: int = 15):
    rows = (
        db.session.query(
            AIUsageLog.account_id,
            func.sum(AIUsageLog.input_tokens).label("input_total"),
            func.sum(AIUsageLog.output_tokens).label("output_total"),
            func.sum(AIUsageLog.cost_usd).label("cost_total"),
            func.count(AIUsageLog.id).label("calls"),
        )
        .filter(
            AIUsageLog.account_id.isnot(None),
            extract("year",  AIUsageLog.created_at) == year,
            extract("month", AIUsageLog.created_at) == month,
        )
        .group_by(AIUsageLog.account_id)
        .order_by(desc("cost_total"))
        .limit(limit)
        .all()
    )
    # Attach account name
    try:
        from app.models import Account
        acct_map = {a.id: a.name for a in Account.query.filter(
            Account.id.in_([r.account_id for r in rows])
        ).all()}
    except Exception:
        acct_map = {}
    return [
        {
            "account_id": r.account_id,
            "account_name": acct_map.get(r.account_id, f"#{r.account_id}"),
            "input_tokens": int(r.input_total or 0),
            "output_tokens": int(r.output_total or 0),
            "cost_usd": float(r.cost_total or 0.0),
            "calls": int(r.calls or 0),
        }
        for r in rows
    ]


def _feature_breakdown(year: int, month: int):
    rows = (
        db.session.query(
            AIUsageLog.feature,
            func.sum(AIUsageLog.input_tokens).label("input_total"),
            func.sum(AIUsageLog.output_tokens).label("output_total"),
            func.sum(AIUsageLog.cost_usd).label("cost_total"),
            func.count(AIUsageLog.id).label("calls"),
        )
        .filter(
            extract("year",  AIUsageLog.created_at) == year,
            extract("month", AIUsageLog.created_at) == month,
        )
        .group_by(AIUsageLog.feature)
        .order_by(desc("cost_total"))
        .all()
    )
    return [
        {
            "feature": r.feature,
            "input_tokens": int(r.input_total or 0),
            "output_tokens": int(r.output_total or 0),
            "cost_usd": float(r.cost_total or 0.0),
            "calls": int(r.calls or 0),
        }
        for r in rows
    ]


def _monthly_totals(year: int, month: int) -> dict:
    row = (
        db.session.query(
            func.sum(AIUsageLog.input_tokens).label("input_total"),
            func.sum(AIUsageLog.output_tokens).label("output_total"),
            func.sum(AIUsageLog.cost_usd).label("cost_total"),
            func.count(AIUsageLog.id).label("calls"),
        )
        .filter(
            extract("year",  AIUsageLog.created_at) == year,
            extract("month", AIUsageLog.created_at) == month,
        )
        .one()
    )
    return {
        "input_tokens": int(row.input_total or 0),
        "output_tokens": int(row.output_total or 0),
        "cost_usd": float(row.cost_total or 0.0),
        "calls": int(row.calls or 0),
    }


def _ensure_default_budgets():
    """Seed default budget rows on first visit."""
    try:
        from app.services.ai_usage_tracker import seed_default_budgets
        seed_default_budgets()
    except Exception:
        pass


@ai_usage_bp.get("/")
@login_required
@require_admin
def dashboard():
    today = date.today()
    year  = int(request.args.get("year",  today.year))
    month = int(request.args.get("month", today.month))

    _ensure_default_budgets()

    try:
        totals   = _monthly_totals(year, month)
        top_accts = _top_accounts_this_month(year, month)
        features  = _feature_breakdown(year, month)
        budgets   = AIBudgetConfig.query.order_by(AIBudgetConfig.plan).all()
    except Exception as exc:
        log.exception("ai_usage dashboard error: %s", exc)
        totals = {"input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0, "calls": 0}
        top_accts = []
        features  = []
        budgets   = []

    return render_template(
        "admin/ai_usage.html",
        totals=totals,
        top_accounts=top_accts,
        features=features,
        budgets=budgets,
        year=year,
        month=month,
    )


@ai_usage_bp.post("/budget/save")
@login_required
@require_admin
def budget_save():
    """Save budget config edits from the admin form."""
    try:
        # Collect plan rows from the form (plan slugs prefixed as plan_*)
        plan_slugs = request.form.getlist("plan_slug")
        for slug in plan_slugs:
            cfg = AIBudgetConfig.query.filter_by(plan=slug).first()
            if not cfg:
                cfg = AIBudgetConfig(plan=slug)
                db.session.add(cfg)

            cfg.monthly_input_tokens   = int(request.form.get(f"{slug}_input_tokens",  0) or 0)
            cfg.monthly_output_tokens  = int(request.form.get(f"{slug}_output_tokens", 0) or 0)
            cfg.monthly_cost_limit_usd = float(request.form.get(f"{slug}_cost_limit",  0) or 0)
            cfg.preferred_model        = (request.form.get(f"{slug}_model") or "").strip()
            cfg.max_tokens_per_call    = int(request.form.get(f"{slug}_max_tokens",    0) or 0)
            cfg.enforce                = (request.form.get(f"{slug}_enforce") == "1")
            cfg.updated_at             = datetime.utcnow()

        db.session.commit()
        flash("Budget configuration saved.", "success")
    except Exception as exc:
        db.session.rollback()
        log.exception("budget_save failed: %s", exc)
        flash(f"Save failed: {exc}", "danger")

    return redirect(url_for("ai_usage_bp.dashboard"))


@ai_usage_bp.get("/account/<int:account_id>")
@login_required
@require_admin
def account_detail(account_id: int):
    """Per-account usage detail for the last 3 months."""
    today = date.today()

    months = []
    y, m = today.year, today.month
    for _ in range(3):
        rows = (
            db.session.query(
                AIUsageLog.feature,
                AIUsageLog.model,
                func.sum(AIUsageLog.input_tokens).label("inp"),
                func.sum(AIUsageLog.output_tokens).label("out"),
                func.sum(AIUsageLog.cost_usd).label("cost"),
                func.count(AIUsageLog.id).label("calls"),
            )
            .filter(
                AIUsageLog.account_id == account_id,
                extract("year",  AIUsageLog.created_at) == y,
                extract("month", AIUsageLog.created_at) == m,
            )
            .group_by(AIUsageLog.feature, AIUsageLog.model)
            .order_by(desc("cost"))
            .all()
        )
        months.append({"year": y, "month": m, "rows": rows})
        m -= 1
        if m == 0:
            m = 12
            y -= 1

    try:
        from app.models import Account
        account = Account.query.get(account_id)
    except Exception:
        account = None

    return render_template("admin/ai_usage_account.html", account=account, months=months)
