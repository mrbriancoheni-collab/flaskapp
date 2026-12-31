# app/google/roas_routes.py
"""
ROAS (Return on Ad Spend) by campaign.

URL prefix: /account/google/ads/roas
"""
from __future__ import annotations

import os
import requests
from flask import Blueprint, jsonify, render_template, current_app
from sqlalchemy import text

from app import db
from app.auth.utils import login_required, current_account_id

roas_bp = Blueprint("roas_bp", __name__, url_prefix="/account/google/ads/roas")

ROAS_QUERY = """
SELECT
  campaign.id,
  campaign.name,
  campaign.status,
  SUM(metrics.cost_micros) AS cost_micros,
  SUM(metrics.conversions) AS conversions,
  SUM(metrics.conversions_value) AS conversion_value,
  SUM(metrics.clicks) AS clicks,
  SUM(metrics.impressions) AS impressions
FROM campaign
WHERE segments.date DURING LAST_30_DAYS
  AND campaign.status != 'REMOVED'
"""


def _get_gads_credentials(aid: int):
    try:
        row = db.session.execute(
            text("SELECT customer_id FROM google_ads_accounts WHERE account_id=:aid LIMIT 1"),
            {"aid": aid},
        ).mappings().first()
        cid = row["customer_id"].replace("-", "") if row else None
        tok = db.session.execute(
            text("SELECT access_token FROM google_oauth_tokens WHERE account_id=:aid AND product='gads' ORDER BY id DESC LIMIT 1"),
            {"aid": aid},
        ).mappings().first()
        at = tok["access_token"] if tok else None
        return cid, at
    except Exception:
        return None, None


def _gaql(aid: int, query: str) -> list:
    cid, at = _get_gads_credentials(aid)
    if not cid or not at:
        return []
    url = f"https://googleads.googleapis.com/v17/customers/{cid}/googleAds:searchStream"
    hdrs = {
        "Authorization": f"Bearer {at}",
        "developer-token": os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN", ""),
        "Content-Type": "application/json",
    }
    login = os.getenv("GOOGLE_ADS_LOGIN_CUSTOMER_ID", "")
    if login:
        hdrs["login-customer-id"] = login.replace("-", "")
    try:
        r = requests.post(url, headers=hdrs, json={"query": query}, timeout=30)
        if not r.ok:
            current_app.logger.warning("GAQL failed %s: %s", r.status_code, r.text[:200])
            return []
        rows = []
        for batch in r.json():
            rows.extend(batch.get("results", []))
        return rows
    except Exception:
        current_app.logger.exception("GAQL request failed")
        return []


def _roas_label(roas) -> str:
    if roas is None:
        return "No data"
    if roas >= 4:
        return "Excellent"
    if roas >= 2:
        return "Good"
    if roas >= 1:
        return "Break-even"
    return "Losing"


def _roas_label_color(label: str) -> str:
    return {
        "Excellent": "green",
        "Good": "blue",
        "Break-even": "amber",
        "Losing": "red",
        "No data": "gray",
    }.get(label, "gray")


def _fallback_from_db(aid: int) -> dict:
    """Fall back to gads_stats_daily — no conversion_value available."""
    try:
        rows = db.session.execute(
            text("""
                SELECT
                  ac.id,
                  ac.name,
                  ac.status,
                  SUM(gs.cost_micros) / 1000000.0 AS cost,
                  SUM(gs.conversions)              AS conversions,
                  SUM(gs.clicks)                   AS clicks,
                  SUM(gs.impressions)              AS impressions
                FROM gads_stats_daily gs
                JOIN ads_campaigns ac ON ac.id = gs.entity_id
                WHERE ac.account_id = :aid
                  AND gs.entity_type = 'campaign'
                  AND gs.date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
                GROUP BY ac.id, ac.name, ac.status
                ORDER BY cost DESC
            """),
            {"aid": aid},
        ).mappings().all()
    except Exception:
        return {"has_data": False, "gaql_failed": True, "campaigns": [], "total_spend": 0.0,
                "total_revenue": 0.0, "account_roas": None, "no_conversion_value": True}

    campaigns = []
    total_spend = 0.0
    for r in rows:
        cost = float(r["cost"] or 0)
        convs = float(r["conversions"] or 0)
        total_spend += cost
        campaigns.append({
            "id": r["id"],
            "name": r["name"],
            "status": r["status"] or "UNKNOWN",
            "cost": round(cost, 2),
            "conversions": round(convs, 1),
            "conversion_value": None,
            "roas": None,
            "roas_label": "No data",
            "roas_color": "gray",
            "cpa": round(cost / convs, 2) if convs > 0 else None,
            "clicks": int(r["clicks"] or 0),
        })

    return {
        "has_data": bool(campaigns),
        "gaql_failed": True,
        "no_conversion_value": True,
        "total_spend": round(total_spend, 2),
        "total_revenue": 0.0,
        "account_roas": None,
        "campaigns": campaigns,
    }


def compute_roas(aid: int) -> dict:
    rows = _gaql(aid, ROAS_QUERY)
    if not rows:
        return _fallback_from_db(aid)

    campaigns = []
    total_spend = 0.0
    total_revenue = 0.0
    has_conv_value = False

    for row in rows:
        c = row.get("campaign", {})
        m = row.get("metrics", {})

        cost_micros = int(m.get("costMicros", 0) or 0)
        cost = cost_micros / 1_000_000
        convs = float(m.get("conversions", 0) or 0)
        conv_value = float(m.get("conversionsValue", 0) or 0)
        clicks = int(m.get("clicks", 0) or 0)
        impressions = int(m.get("impressions", 0) or 0)

        if conv_value > 0:
            has_conv_value = True

        roas = round(conv_value / cost, 2) if cost > 0 and conv_value > 0 else None
        label = _roas_label(roas)

        total_spend += cost
        total_revenue += conv_value

        campaigns.append({
            "id": c.get("id"),
            "name": c.get("name", "Unknown"),
            "status": c.get("status", "UNKNOWN"),
            "cost": round(cost, 2),
            "conversions": round(convs, 1),
            "conversion_value": round(conv_value, 2) if conv_value else None,
            "roas": roas,
            "roas_label": label,
            "roas_color": _roas_label_color(label),
            "cpa": round(cost / convs, 2) if convs > 0 else None,
            "clicks": clicks,
            "impressions": impressions,
        })

    campaigns.sort(key=lambda x: x["cost"], reverse=True)

    account_roas = round(total_revenue / total_spend, 2) if total_spend > 0 and total_revenue > 0 else None

    return {
        "has_data": bool(campaigns),
        "gaql_failed": False,
        "no_conversion_value": not has_conv_value,
        "total_spend": round(total_spend, 2),
        "total_revenue": round(total_revenue, 2),
        "account_roas": account_roas,
        "account_roas_label": _roas_label(account_roas),
        "account_roas_color": _roas_label_color(_roas_label(account_roas)),
        "campaigns": campaigns,
    }


@roas_bp.get("/", endpoint="roas_dashboard")
@login_required
def roas_dashboard():
    aid = current_account_id()
    roas = compute_roas(aid)
    return render_template("google/roas.html", roas=roas)


@roas_bp.get("/data.json", endpoint="roas_data")
@login_required
def roas_data():
    aid = current_account_id()
    return jsonify(compute_roas(aid))
