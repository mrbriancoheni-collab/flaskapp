# app/services/ads_flag_engine.py
"""
Flag engine for the Admin Google Ads Command Center.

Computes portfolio-level vitals and per-account flags from stored snapshots.
Called by the nightly sync job and on-demand from admin routes.
"""
from __future__ import annotations

import logging
from datetime import date, timedelta
from typing import Any, Dict, List, Optional, Tuple

from app import db
from app.models_command_center import (
    AccountFlag, AccountMetricsSnapshot, ManagedAccount, VITAL_KEYS,
)

logger = logging.getLogger(__name__)

# --- Portfolio defaults (all configurable per account) --------------------
DEFAULTS = {
    "min_volume_leads": 20,
    "min_volume_clicks": 200,
    "threshold_lead_drop_pct": 0.10,
    "threshold_cpc_rise_pct": 0.10,
    "threshold_cpql_rise_pct": 0.15,
    "threshold_conv_drop_pct": 0.15,
    "threshold_intent_share_min": 0.70,
    "missed_call_threshold_pct": 0.15,
    "spend_pace_amber_pct": 0.10,   # 10% off pace = amber
    "spend_pace_red_pct": 0.25,     # 25% off pace = red
}


def _get_window(
    managed_account_id: int, end: date, days: int
) -> Optional[AccountMetricsSnapshot]:
    """Aggregate snapshots over [end-days+1 .. end] into one pseudo-row."""
    start = end - timedelta(days=days - 1)
    rows = (
        AccountMetricsSnapshot.query
        .filter(
            AccountMetricsSnapshot.managed_account_id == managed_account_id,
            AccountMetricsSnapshot.snapshot_date >= start,
            AccountMetricsSnapshot.snapshot_date <= end,
        )
        .all()
    )
    if not rows:
        return None

    agg: Dict[str, Any] = {
        "impressions": 0, "clicks": 0, "spend_cents": 0, "conversions": 0.0,
        "calls_total": 0, "calls_missed": 0, "leads_qualified": 0, "booked_jobs_count": 0,
        "intent_share_sum": 0.0, "intent_share_count": 0,
        "budget_lost_share_sum": 0.0, "rank_lost_share_sum": 0.0, "share_count": 0,
        "tracking_broken_days": 0, "total_days": len(rows),
    }
    for r in rows:
        agg["impressions"] += (r.impressions or 0)
        agg["clicks"] += (r.clicks or 0)
        agg["spend_cents"] += (r.spend_cents or 0)
        agg["conversions"] += (r.conversions or 0.0)
        agg["calls_total"] += (r.calls_total or 0)
        agg["calls_missed"] += (r.calls_missed or 0)
        agg["leads_qualified"] += (r.leads_qualified or 0)
        agg["booked_jobs_count"] += (r.booked_jobs_count or 0)
        if r.intent_share is not None:
            agg["intent_share_sum"] += r.intent_share
            agg["intent_share_count"] += 1
        if r.budget_lost_share is not None:
            agg["budget_lost_share_sum"] += r.budget_lost_share
            agg["rank_lost_share_sum"] += (r.rank_lost_share or 0.0)
            agg["share_count"] += 1
        if r.tracking_healthy is False:
            agg["tracking_broken_days"] += 1

    # Derived
    agg["cpc_cents"] = int(agg["spend_cents"] / agg["clicks"]) if agg["clicks"] > 0 else None
    agg["conv_rate"] = agg["conversions"] / agg["clicks"] if agg["clicks"] > 0 else None
    agg["cpql_cents"] = int(agg["spend_cents"] / agg["leads_qualified"]) if agg["leads_qualified"] > 0 else None
    agg["cpbj_cents"] = int(agg["spend_cents"] / agg["booked_jobs_count"]) if agg["booked_jobs_count"] > 0 else None
    agg["intent_share"] = (
        agg["intent_share_sum"] / agg["intent_share_count"]
        if agg["intent_share_count"] > 0 else None
    )
    agg["budget_lost_share"] = (
        agg["budget_lost_share_sum"] / agg["share_count"]
        if agg["share_count"] > 0 else None
    )
    agg["tracking_healthy"] = agg["tracking_broken_days"] == 0
    return agg


def _pct_change(current, prior):
    if prior is None or prior == 0 or current is None:
        return None
    return (current - prior) / abs(prior)


def _flag_or_resolve(
    account: ManagedAccount,
    vital_key: str,
    severity: str,
    triggered: bool,
    current_value,
    baseline_value,
    pct_change,
    hint: str,
):
    """Upsert / resolve a flag. Requires 2 consecutive checks for activation."""
    existing: Optional[AccountFlag] = (
        AccountFlag.query
        .filter_by(managed_account_id=account.id, vital_key=vital_key)
        .first()
    )

    if triggered:
        if existing:
            existing.last_seen = db.func.now()
            existing.consecutive_checks += 1
            existing.current_value = current_value
            existing.pct_change = pct_change
            existing.hint = hint
            existing.severity = severity
            if existing.status == "snoozed":
                from datetime import datetime
                if existing.snooze_until and existing.snooze_until < datetime.utcnow():
                    existing.status = "active"
            elif existing.consecutive_checks >= 2:
                existing.status = "active"
        else:
            new_flag = AccountFlag(
                managed_account_id=account.id,
                vital_key=vital_key,
                severity=severity,
                status="pending",   # needs 2 checks before active
                hint=hint,
                current_value=current_value,
                baseline_value=baseline_value,
                pct_change=pct_change,
                consecutive_checks=1,
            )
            db.session.add(new_flag)
    else:
        if existing and existing.status != "resolved":
            existing.consecutive_checks = 0
            existing.status = "resolved"


def run_flag_engine(account: ManagedAccount) -> List[AccountFlag]:
    """
    Evaluate all vitals for one account and upsert flags.
    Returns list of active flags after evaluation.
    """
    today = date.today()
    current_window = _get_window(account.id, today, 28)
    prior_window = _get_window(account.id, today - timedelta(days=28), 28)

    if not current_window:
        logger.debug("No data for account %s, skipping flag engine", account.id)
        return []

    def threshold(key: str):
        return getattr(account, key, None) or DEFAULTS.get(key)

    min_leads = threshold("min_volume_leads")
    min_clicks = threshold("min_volume_clicks")

    # Minimum volume guard
    has_volume = (
        (current_window.get("leads_qualified") or 0) >= min_leads
        or (current_window.get("clicks") or 0) >= min_clicks
    )

    # --- tracking health (always fires regardless of volume) ---
    tracking_ok = current_window.get("tracking_healthy", True)
    _flag_or_resolve(
        account, "tracking_health", "red",
        triggered=not tracking_ok,
        current_value=0 if not tracking_ok else 1,
        baseline_value=1,
        pct_change=None,
        hint="Conversion tracking is broken — calls or forms not firing. All other numbers are unreliable until fixed.",
    )

    if not has_volume:
        db.session.commit()
        return account.active_flags

    prior = prior_window or {}

    # --- lead volume ---
    leads_now = current_window.get("leads_qualified") or 0
    leads_prior = prior.get("leads_qualified") or 0
    lead_drop = _pct_change(leads_now, leads_prior)
    _flag_or_resolve(
        account, "lead_volume", "amber",
        triggered=bool(lead_drop is not None and lead_drop <= -threshold("threshold_lead_drop_pct")),
        current_value=leads_now,
        baseline_value=leads_prior,
        pct_change=lead_drop,
        hint=f"Qualified leads down {abs(lead_drop * 100):.0f}% vs prior 28 days ({leads_now} vs {leads_prior}).",
    )

    # --- CPC ---
    cpc_now = current_window.get("cpc_cents")
    cpc_prior = prior.get("cpc_cents")
    cpc_rise = _pct_change(cpc_now, cpc_prior)
    _flag_or_resolve(
        account, "cpc", "amber",
        triggered=bool(cpc_rise is not None and cpc_rise >= threshold("threshold_cpc_rise_pct")),
        current_value=cpc_now,
        baseline_value=cpc_prior,
        pct_change=cpc_rise,
        hint=f"CPC up {cpc_rise * 100:.0f}% vs prior period (${(cpc_now or 0)/100:.2f} vs ${(cpc_prior or 0)/100:.2f}).",
    )

    # --- Cost per qualified lead ---
    cpql_now = current_window.get("cpql_cents")
    cpql_prior = prior.get("cpql_cents")
    cpql_rise = _pct_change(cpql_now, cpql_prior)
    _flag_or_resolve(
        account, "cpql", "amber",
        triggered=bool(cpql_rise is not None and cpql_rise >= threshold("threshold_cpql_rise_pct")),
        current_value=cpql_now,
        baseline_value=cpql_prior,
        pct_change=cpql_rise,
        hint=f"Cost per qualified lead up {cpql_rise * 100:.0f}%.",
    )

    # --- Conversion rate ---
    conv_now = current_window.get("conv_rate")
    conv_prior = prior.get("conv_rate")
    conv_drop = _pct_change(conv_now, conv_prior)
    _flag_or_resolve(
        account, "conv_rate", "amber",
        triggered=bool(conv_drop is not None and conv_drop <= -threshold("threshold_conv_drop_pct")),
        current_value=conv_now,
        baseline_value=conv_prior,
        pct_change=conv_drop,
        hint=f"Conversion rate down {abs(conv_drop * 100):.0f}%.",
    )

    # --- Cost per booked job (RED if over allowable) ---
    cpbj_now = current_window.get("cpbj_cents")
    allowable = account.allowable_cpbj_cents
    _flag_or_resolve(
        account, "cpbj", "red",
        triggered=bool(allowable and cpbj_now and cpbj_now > allowable),
        current_value=cpbj_now,
        baseline_value=allowable,
        pct_change=_pct_change(cpbj_now, allowable),
        hint=f"Cost per booked job ${(cpbj_now or 0)/100:.0f} exceeds allowable ${(allowable or 0)/100:.0f}.",
    )

    # --- Spend pace ---
    if account.monthly_ad_budget_cents:
        days_elapsed = today.day
        days_in_month = 30
        expected_spend = int(account.monthly_ad_budget_cents * days_elapsed / days_in_month)
        actual_spend = current_window.get("spend_cents") or 0
        pace_pct = _pct_change(actual_spend, expected_spend)
        amber_t = threshold("spend_pace_amber_pct")
        red_t = threshold("spend_pace_red_pct")
        severity = "red" if pace_pct is not None and abs(pace_pct) >= red_t else "amber"
        _flag_or_resolve(
            account, "spend_pace", severity,
            triggered=bool(pace_pct is not None and abs(pace_pct) >= amber_t),
            current_value=actual_spend,
            baseline_value=expected_spend,
            pct_change=pace_pct,
            hint=f"Spend ${actual_spend/100:.0f} vs ${expected_spend/100:.0f} expected ({pace_pct * 100:+.0f}%).",
        )

    # --- Purchase intent share ---
    intent = current_window.get("intent_share")
    intent_min = threshold("threshold_intent_share_min")
    _flag_or_resolve(
        account, "intent_share", "amber",
        triggered=bool(intent is not None and intent < intent_min),
        current_value=intent,
        baseline_value=intent_min,
        pct_change=None,
        hint=f"Only {(intent or 0)*100:.0f}% of spend on purchase-intent terms (target ≥{intent_min*100:.0f}%).",
    )

    # --- Missed call rate ---
    calls_total = current_window.get("calls_total") or 0
    calls_missed = current_window.get("calls_missed") or 0
    missed_rate = calls_missed / calls_total if calls_total > 0 else None
    missed_threshold = threshold("missed_call_threshold_pct")
    _flag_or_resolve(
        account, "missed_call_rate", "red",
        triggered=bool(missed_rate is not None and missed_rate > missed_threshold),
        current_value=missed_rate,
        baseline_value=missed_threshold,
        pct_change=None,
        hint=f"Missed call rate {(missed_rate or 0)*100:.0f}% exceeds {missed_threshold*100:.0f}% threshold.",
    )

    # --- Impression share (context, no flag) ---
    # Stored in snapshots but not flagged per spec

    db.session.commit()
    return account.active_flags


def build_diagnosis_hints(account: ManagedAccount) -> List[str]:
    """Return combined diagnosis hints when multiple flags are active."""
    flags = {f.vital_key: f for f in account.active_flags}
    hints = []

    if "tracking_health" in flags:
        hints.append(
            "Tracking is broken — fix this first. All other metrics are unreliable."
        )
        return hints  # stop here, everything else is noise

    cpc_up = "cpc" in flags
    leads_flat = "lead_volume" in flags
    conv_down = "conv_rate" in flags

    budget_lost = None
    if account.snapshots.count():
        last = account.snapshots.order_by(AccountMetricsSnapshot.snapshot_date.desc()).first()
        budget_lost = last.budget_lost_share if last else None

    if cpc_up and leads_flat and budget_lost is not None and budget_lost < 0.1:
        hints.append(
            "CPC rising, leads flat, and budget is NOT losing impression share → "
            "likely hitting the demand ceiling. Check the ceiling tracker before adding budget."
        )
    elif leads_flat and budget_lost is not None and budget_lost > 0.2:
        hints.append(
            "Leads flat with high budget-lost impression share → budget is the constraint. "
            "Raise the budget or reallocate spend from lower-intent campaigns."
        )

    if cpc_up and conv_down:
        hints.append(
            "CPC up and conversion rate down together often signal intent drift — "
            "ads are showing for broader, lower-intent searches. Review search terms and add negatives."
        )

    if "cpbj" in flags and not leads_flat:
        hints.append(
            "Cost per booked job is over target but lead volume looks healthy — "
            "this is likely a lead quality or sales follow-up issue, not an ads problem."
        )

    return hints


def compute_portfolio_vitals(accounts: List[ManagedAccount]) -> Dict[str, Any]:
    """Aggregate across all active accounts into portfolio-level tiles."""
    today = date.today()
    totals_now: Dict[str, float] = {
        "spend_cents": 0, "leads": 0, "clicks": 0, "booked_jobs": 0,
        "cpc_sum": 0, "cpc_count": 0, "cpql_sum": 0, "cpql_count": 0,
        "cpbj_sum": 0, "cpbj_count": 0, "conv_sum": 0, "conv_count": 0,
        "intent_sum": 0, "intent_count": 0,
        "tracking_broken": 0, "total": 0,
    }
    totals_prior: Dict[str, float] = dict(totals_now)

    flag_counts: Dict[str, int] = {k: 0 for k in VITAL_KEYS}

    for acct in accounts:
        cur = _get_window(acct.id, today, 28)
        pri = _get_window(acct.id, today - timedelta(days=28), 28)
        if not cur:
            continue

        totals_now["total"] += 1
        totals_now["spend_cents"] += cur.get("spend_cents") or 0
        totals_now["leads"] += cur.get("leads_qualified") or 0
        totals_now["clicks"] += cur.get("clicks") or 0
        totals_now["booked_jobs"] += cur.get("booked_jobs_count") or 0
        if cur.get("cpc_cents"):
            totals_now["cpc_sum"] += cur["cpc_cents"]; totals_now["cpc_count"] += 1
        if cur.get("cpql_cents"):
            totals_now["cpql_sum"] += cur["cpql_cents"]; totals_now["cpql_count"] += 1
        if cur.get("cpbj_cents"):
            totals_now["cpbj_sum"] += cur["cpbj_cents"]; totals_now["cpbj_count"] += 1
        if cur.get("conv_rate") is not None:
            totals_now["conv_sum"] += cur["conv_rate"]; totals_now["conv_count"] += 1
        if cur.get("intent_share") is not None:
            totals_now["intent_sum"] += cur["intent_share"]; totals_now["intent_count"] += 1
        if cur.get("tracking_healthy") is False:
            totals_now["tracking_broken"] += 1

        if pri:
            totals_prior["spend_cents"] += pri.get("spend_cents") or 0
            totals_prior["leads"] += pri.get("leads_qualified") or 0
            totals_prior["clicks"] += pri.get("clicks") or 0

        for f in acct.active_flags:
            flag_counts[f.vital_key] = flag_counts.get(f.vital_key, 0) + 1

    def avg(s, c): return s / c if c > 0 else None
    def pct(a, b): return _pct_change(a, b)

    return {
        "accounts_with_data": int(totals_now["total"]),
        "lead_volume": {
            "value": int(totals_now["leads"]),
            "prior": int(totals_prior["leads"]),
            "pct_change": pct(totals_now["leads"], totals_prior["leads"]),
            "flag_count": flag_counts.get("lead_volume", 0),
        },
        "cpc": {
            "value_cents": int(avg(totals_now["cpc_sum"], totals_now["cpc_count"]) or 0),
            "flag_count": flag_counts.get("cpc", 0),
        },
        "cpql": {
            "value_cents": int(avg(totals_now["cpql_sum"], totals_now["cpql_count"]) or 0),
            "flag_count": flag_counts.get("cpql", 0),
        },
        "conv_rate": {
            "value": avg(totals_now["conv_sum"], totals_now["conv_count"]),
            "flag_count": flag_counts.get("conv_rate", 0),
        },
        "cpbj": {
            "value_cents": int(avg(totals_now["cpbj_sum"], totals_now["cpbj_count"]) or 0),
            "flag_count": flag_counts.get("cpbj", 0),
        },
        "spend_pace": {
            "value_cents": int(totals_now["spend_cents"]),
            "flag_count": flag_counts.get("spend_pace", 0),
        },
        "tracking_health": {
            "broken_count": int(totals_now["tracking_broken"]),
            "flag_count": flag_counts.get("tracking_health", 0),
        },
        "intent_share": {
            "value": avg(totals_now["intent_sum"], totals_now["intent_count"]),
            "flag_count": flag_counts.get("intent_share", 0),
        },
        "missed_call_rate": {
            "flag_count": flag_counts.get("missed_call_rate", 0),
        },
    }
