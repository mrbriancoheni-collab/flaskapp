# app/google/pacing_routes.py
"""
Budget Pacing & Conversion Health Routes

URL prefix: /account/google/ads/pacing
"""
from __future__ import annotations

import calendar
from datetime import date, timedelta
from typing import Any, Dict, List

from flask import Blueprint, current_app, jsonify, render_template
from sqlalchemy import text

from app import db
from app.auth.utils import current_account_id, login_required
from app.services.issue_tracker import upsert_issue, resolve_issue

pacing_bp = Blueprint("pacing_bp", __name__, url_prefix="/account/google/ads/pacing")


# ---------------------------------------------------------------------------
# Core logic
# ---------------------------------------------------------------------------

def compute_budget_pacing(aid: int) -> List[Dict[str, Any]]:
    """
    For each active campaign return pacing metrics for the current month.
    Sorted by abs(over_under_pct) descending so worst offenders appear first.
    """
    today = date.today()
    first_of_month = today.replace(day=1)
    total_days = calendar.monthrange(today.year, today.month)[1]
    days_elapsed = today.day
    days_remaining = total_days - days_elapsed

    try:
        # Fetch campaigns with daily_budget
        camp_rows = db.session.execute(
            text("""
                SELECT id, name, daily_budget
                FROM ads_campaigns
                WHERE account_id = :aid
                  AND status = 'ENABLED'
                  AND daily_budget IS NOT NULL
                  AND daily_budget > 0
                ORDER BY name
            """),
            {"aid": aid},
        ).mappings().all()
    except Exception:
        current_app.logger.exception("pacing: failed to fetch campaigns for aid=%s", aid)
        return []

    if not camp_rows:
        return []

    campaign_ids = [r["id"] for r in camp_rows]
    id_placeholders = ", ".join(str(cid) for cid in campaign_ids)

    try:
        spend_rows = db.session.execute(
            text(f"""
                SELECT entity_id, SUM(cost_micros) / 1000000.0 AS spend
                FROM gads_stats_daily
                WHERE entity_id IN ({id_placeholders})
                  AND entity_type = 'campaign'
                  AND date >= :first_of_month
                GROUP BY entity_id
            """),
            {"first_of_month": first_of_month.isoformat()},
        ).mappings().all()
    except Exception:
        current_app.logger.exception("pacing: failed to fetch spend for aid=%s", aid)
        spend_rows = []

    spend_by_campaign = {r["entity_id"]: float(r["spend"] or 0) for r in spend_rows}

    results = []
    for c in camp_rows:
        cid = c["id"]
        name = c["name"]
        daily_budget = float(c["daily_budget"])
        actual_spend = spend_by_campaign.get(cid, 0.0)
        expected_spend = daily_budget * days_elapsed
        monthly_budget = daily_budget * total_days

        if expected_spend > 0:
            pacing_ratio = actual_spend / expected_spend
        else:
            pacing_ratio = 1.0

        over_under_pct = round((pacing_ratio - 1) * 100, 1)

        if pacing_ratio > 1.15:
            pacing_status = "overpacing"
        elif pacing_ratio < 0.85:
            pacing_status = "underpacing"
        else:
            pacing_status = "on_track"

        projected_month_end = (actual_spend / days_elapsed * total_days) if days_elapsed > 0 else 0.0

        results.append({
            "campaign_id": cid,
            "name": name,
            "daily_budget": round(daily_budget, 2),
            "monthly_budget": round(monthly_budget, 2),
            "actual_spend": round(actual_spend, 2),
            "expected_spend": round(expected_spend, 2),
            "pacing_ratio": round(pacing_ratio, 3),
            "over_under_pct": over_under_pct,
            "pacing_status": pacing_status,
            "projected_month_end": round(projected_month_end, 2),
            "days_elapsed": days_elapsed,
            "days_remaining": days_remaining,
            "total_days": total_days,
        })

    results.sort(key=lambda r: abs(r["over_under_pct"]), reverse=True)
    return results


def check_conversion_health(aid: int) -> Dict[str, Any]:
    """
    Compare conversions in the last 7 days vs the prior 7 days.
    Returns a health status dict with a human-readable message.
    """
    today = date.today()
    last7_start = today - timedelta(days=7)
    prior7_start = today - timedelta(days=14)

    try:
        rows = db.session.execute(
            text("""
                SELECT
                    SUM(CASE WHEN gs.date >= :last7_start THEN gs.conversions ELSE 0 END) AS last_7,
                    SUM(CASE WHEN gs.date < :last7_start AND gs.date >= :prior7_start THEN gs.conversions ELSE 0 END) AS prior_7,
                    MAX(CASE WHEN gs.conversions > 0 THEN gs.date ELSE NULL END) AS last_conv_date
                FROM gads_stats_daily gs
                JOIN ads_campaigns ac ON ac.id = gs.entity_id
                WHERE ac.account_id = :aid
                  AND gs.entity_type = 'campaign'
                  AND gs.date >= :prior7_start
            """),
            {
                "aid": aid,
                "last7_start": last7_start.isoformat(),
                "prior7_start": prior7_start.isoformat(),
            },
        ).mappings().first()
    except Exception:
        current_app.logger.exception("conversion_health: query failed for aid=%s", aid)
        return {"status": "unknown", "message": "Could not check conversion data."}

    last_7 = float((rows or {}).get("last_7") or 0)
    prior_7 = float((rows or {}).get("prior_7") or 0)
    last_conv_date_raw = (rows or {}).get("last_conv_date")

    last_conv_date = str(last_conv_date_raw) if last_conv_date_raw else None
    days_since = (today - last_conv_date_raw).days if last_conv_date_raw else None

    if prior_7 > 0:
        delta_pct = round((last_7 - prior_7) / prior_7 * 100, 1)
    else:
        delta_pct = None

    if last_7 == 0 and prior_7 > 0:
        status = "critical"
        msg = (
            f"No conversions in the last 7 days, but {int(prior_7)} in the 7 days before that. "
            "Check that your conversion tags are still firing."
        )
        try:
            from app.services.questionnaire_service import alert_admin
            alert_admin(
                aid,
                "anomaly_no_conversions",
                f"0 conversions last 7 days vs {int(prior_7)} prior 7 days",
                tool="google_ads",
            )
        except Exception:
            current_app.logger.exception("conversion_health: alert_admin failed")
    elif delta_pct is not None and delta_pct < -50:
        status = "warning"
        msg = (
            f"Conversions are down {abs(delta_pct):.0f}% vs last week "
            f"({int(last_7)} vs {int(prior_7)}). Consider reviewing your campaigns."
        )
    elif last_7 == 0 and prior_7 == 0:
        status = "no_data"
        msg = "No conversion data found for the last 14 days."
    else:
        status = "healthy"
        if delta_pct is not None and delta_pct > 0:
            msg = f"Conversions are up {delta_pct:.0f}% vs last week ({int(last_7)} vs {int(prior_7)})."
        else:
            msg = f"{int(last_7)} conversions in the last 7 days."

    return {
        "last_7_days": last_7,
        "prior_7_days": prior_7,
        "delta_pct": delta_pct,
        "status": status,
        "last_conversion_date": last_conv_date,
        "days_since_conversion": days_since,
        "message": msg,
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

def _track_pacing_issues(aid: int, campaigns: list) -> None:
    """Write pacing issues to the command center issue tracker."""
    try:
        over = [c for c in campaigns if c.get("pacing_status") == "overpacing"]
        under = [c for c in campaigns if c.get("pacing_status") == "underpacing"]
        if over:
            upsert_issue(
                aid, source="pacing", issue_type="overpacing",
                level="warning",
                title=f"{len(over)} campaign{'s' if len(over) > 1 else ''} overpacing budget",
                body=(
                    f"{len(over)} campaign{'s' if len(over) > 1 else ''} "
                    f"{'are' if len(over) > 1 else 'is'} on track to exceed monthly budget. "
                    "Review and reduce daily bids or pause to avoid overspend."
                ),
                cta_label="Fix Pacing", cta_url="/account/google/ads/pacing",
                metadata={"count": len(over), "names": [c["name"] for c in over[:3]]},
            )
        else:
            resolve_issue(aid, source="pacing", issue_type="overpacing")
        if under:
            upsert_issue(
                aid, source="pacing", issue_type="underpacing",
                level="info",
                title=f"{len(under)} campaign{'s' if len(under) > 1 else ''} underpacing",
                body=(
                    f"{len(under)} campaign{'s' if len(under) > 1 else ''} spending well below "
                    "expected pace — check if paused or bids are too low."
                ),
                cta_label="Review Pacing", cta_url="/account/google/ads/pacing",
                metadata={"count": len(under), "names": [c["name"] for c in under[:3]]},
            )
        else:
            resolve_issue(aid, source="pacing", issue_type="underpacing")
    except Exception:
        current_app.logger.debug("pacing: issue tracking skipped")


@pacing_bp.get("/", endpoint="pacing_index")
@login_required
def pacing_index():
    aid = current_account_id()
    campaigns = compute_budget_pacing(aid)
    _track_pacing_issues(aid, campaigns)
    return render_template("google/pacing.html", campaigns=campaigns)


@pacing_bp.get("/pacing.json", endpoint="pacing_json")
@login_required
def pacing_json():
    aid = current_account_id()
    campaigns = compute_budget_pacing(aid)
    _track_pacing_issues(aid, campaigns)
    return jsonify(campaigns=campaigns)


@pacing_bp.get("/conversion-health.json", endpoint="conversion_health_json")
@login_required
def conversion_health_json():
    aid = current_account_id()
    return jsonify(check_conversion_health(aid))
