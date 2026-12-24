# app/google/audience_routes.py
"""
Audience & Demographic bid modifier analysis.

URL prefix: /account/google/ads/audiences
"""
from __future__ import annotations

import os
import requests
from flask import Blueprint, jsonify, render_template, current_app
from sqlalchemy import text

from app import db
from app.auth.utils import login_required, current_account_id

audience_bp = Blueprint("audience_bp", __name__, url_prefix="/account/google/ads/audiences")

AUDIENCE_QUERY = """
SELECT
  ad_group_criterion.criterion_id,
  ad_group_criterion.type,
  ad_group_criterion.bid_modifier,
  campaign.name,
  ad_group.name,
  metrics.impressions,
  metrics.clicks,
  metrics.cost_micros,
  metrics.conversions
FROM ad_group_criterion
WHERE segments.date DURING LAST_30_DAYS
  AND ad_group_criterion.type IN ('USER_LIST', 'USER_INTEREST')
  AND ad_group_criterion.status != 'REMOVED'
"""

DEMOGRAPHIC_QUERY = """
SELECT
  ad_group_criterion.criterion_id,
  ad_group_criterion.type,
  ad_group_criterion.age_range.type,
  ad_group_criterion.gender.type,
  ad_group_criterion.bid_modifier,
  campaign.name,
  metrics.impressions,
  metrics.clicks,
  metrics.cost_micros,
  metrics.conversions,
  metrics.average_cpc
FROM ad_group_criterion
WHERE segments.date DURING LAST_30_DAYS
  AND ad_group_criterion.type IN ('AGE_RANGE', 'GENDER')
  AND ad_group_criterion.status != 'REMOVED'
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


def _recommend_modifier(conv_rate: float | None, avg_conv_rate: float, cost: float) -> tuple[str | None, str]:
    """Return (modifier_str, reason) recommendation."""
    if conv_rate is None or avg_conv_rate == 0:
        return None, "Not enough data to recommend."

    if conv_rate >= avg_conv_rate * 1.5:
        pct = "+50%" if conv_rate >= avg_conv_rate * 2.5 else "+20%"
        return pct, f"Conv rate {conv_rate:.1f}% is well above your {avg_conv_rate:.1f}% average — bid up."
    if conv_rate < avg_conv_rate * 0.5 and cost > 50:
        return "-25%", f"Conv rate {conv_rate:.1f}% is well below your {avg_conv_rate:.1f}% average with ${cost:.0f} spent — reduce bid."
    return None, "Performance is in line with your average — no change needed."


def _modifier_display(val) -> str:
    if val is None:
        return "—"
    try:
        v = float(val)
        if v == 0:
            return "No adjustment"
        if v == -1:
            return "Excluded"
        pct = round(v * 100)
        return f"+{pct}%" if pct > 0 else f"{pct}%"
    except Exception:
        return str(val)


def get_audience_analysis(aid: int) -> dict:
    aud_rows = _gaql(aid, AUDIENCE_QUERY)
    dem_rows = _gaql(aid, DEMOGRAPHIC_QUERY)

    if not aud_rows and not dem_rows:
        return {
            "has_data": False,
            "message": "No audience or demographic data found. Make sure remarketing lists or audience targeting is active on at least one campaign.",
            "account_avg_cpa": None,
            "account_avg_conv_rate": None,
            "audiences": [],
            "demographics": [],
        }

    # Compute account averages from demographic rows (broader sample)
    all_clicks = sum(int((r.get("metrics") or {}).get("clicks", 0) or 0) for r in dem_rows)
    all_convs = sum(float((r.get("metrics") or {}).get("conversions", 0) or 0) for r in dem_rows)
    all_cost = sum(int((r.get("metrics") or {}).get("costMicros", 0) or 0) / 1_000_000 for r in dem_rows)
    avg_conv_rate = (all_convs / all_clicks * 100) if all_clicks > 0 else 0.0
    avg_cpa = (all_cost / all_convs) if all_convs > 0 else None

    audiences = []
    for row in aud_rows:
        c = row.get("adGroupCriterion", {}) or row.get("ad_group_criterion", {})
        m = row.get("metrics", {}) or {}
        camp = row.get("campaign", {}) or {}
        ag = row.get("adGroup", {}) or row.get("ad_group", {})

        clicks = int(m.get("clicks", 0) or 0)
        convs = float(m.get("conversions", 0) or 0)
        cost = int(m.get("costMicros", 0) or 0) / 1_000_000
        bid_mod = c.get("bidModifier")
        crit_type = c.get("type", "")

        conv_rate = (convs / clicks * 100) if clicks > 0 else None
        cpa = round(cost / convs, 2) if convs > 0 else None
        rec_mod, reason = _recommend_modifier(conv_rate, avg_conv_rate, cost)

        label = f"{crit_type.replace('_', ' ').title()}"

        audiences.append({
            "id": c.get("criterionId"),
            "label": label,
            "campaign": camp.get("name", ""),
            "ad_group": ag.get("name", "") if ag else "",
            "impressions": int(m.get("impressions", 0) or 0),
            "clicks": clicks,
            "conversions": round(convs, 1),
            "cost": round(cost, 2),
            "conv_rate": round(conv_rate, 1) if conv_rate is not None else None,
            "cpa": cpa,
            "current_modifier": _modifier_display(bid_mod),
            "current_modifier_raw": bid_mod,
            "recommended_modifier": rec_mod,
            "recommendation_reason": reason,
            "has_recommendation": rec_mod is not None,
        })

    demographics = []
    for row in dem_rows:
        c = row.get("adGroupCriterion", {}) or row.get("ad_group_criterion", {})
        m = row.get("metrics", {}) or {}
        camp = row.get("campaign", {}) or {}

        clicks = int(m.get("clicks", 0) or 0)
        convs = float(m.get("conversions", 0) or 0)
        cost = int(m.get("costMicros", 0) or 0) / 1_000_000
        bid_mod = c.get("bidModifier")
        crit_type = c.get("type", "")

        # Get segment label
        if crit_type == "AGE_RANGE":
            seg = (c.get("ageRange") or {}).get("type", "Unknown")
            seg_label = seg.replace("AGE_RANGE_", "").replace("_", "–")
        elif crit_type == "GENDER":
            seg = (c.get("gender") or {}).get("type", "Unknown")
            seg_label = seg.replace("GENDER_", "").title()
        else:
            seg_label = crit_type

        conv_rate = (convs / clicks * 100) if clicks > 0 else None
        cpa = round(cost / convs, 2) if convs > 0 else None
        rec_mod, reason = _recommend_modifier(conv_rate, avg_conv_rate, cost)

        demographics.append({
            "id": c.get("criterionId"),
            "segment": seg_label,
            "type": crit_type,
            "campaign": camp.get("name", ""),
            "impressions": int(m.get("impressions", 0) or 0),
            "clicks": clicks,
            "conversions": round(convs, 1),
            "cost": round(cost, 2),
            "conv_rate": round(conv_rate, 1) if conv_rate is not None else None,
            "cpa": cpa,
            "avg_cpc": round(float(m.get("averageCpc", 0) or 0) / 1_000_000, 2),
            "current_modifier": _modifier_display(bid_mod),
            "current_modifier_raw": bid_mod,
            "recommended_modifier": rec_mod,
            "recommendation_reason": reason,
            "has_recommendation": rec_mod is not None,
        })

    demographics.sort(key=lambda x: x["cost"], reverse=True)
    audiences.sort(key=lambda x: x["cost"], reverse=True)

    return {
        "has_data": True,
        "account_avg_cpa": round(avg_cpa, 2) if avg_cpa else None,
        "account_avg_conv_rate": round(avg_conv_rate, 2),
        "audiences": audiences,
        "demographics": demographics,
    }


@audience_bp.get("/", endpoint="audiences_dashboard")
@login_required
def audiences_dashboard():
    aid = current_account_id()
    analysis = get_audience_analysis(aid)
    return render_template("google/audiences.html", analysis=analysis)


@audience_bp.get("/data.json", endpoint="audiences_data")
@login_required
def audiences_data():
    aid = current_account_id()
    return jsonify(get_audience_analysis(aid))
