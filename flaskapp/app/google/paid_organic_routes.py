# app/google/paid_organic_routes.py
"""
Paid vs. Organic Gap Analysis

Compares GSC organic search queries with paid search terms to surface:
  1. unnecessary_paid  - top-3 organic + paid + zero conversions = wasted spend
  2. protect_organic   - top-3 organic + paid + conversions > 0 = keep (brand defense)
  3. paid_gap          - position > 10 + high impressions + not in paid = opportunity
  4. quick_win         - position 4-10 + decent impressions = SEO nudge

Blueprint: paid_organic_bp  url_prefix: /account/google/ads/paid-organic
"""
from __future__ import annotations

import requests
from datetime import date, timedelta
from urllib.parse import quote
from typing import Any

from flask import Blueprint, current_app, jsonify, render_template
from sqlalchemy import text

from app import db
from app.auth.utils import login_required, current_account_id

paid_organic_bp = Blueprint(
    "paid_organic_bp", __name__, url_prefix="/account/google/ads/paid-organic"
)


# ---------------------------------------------------------------------------
# DB helpers
# ---------------------------------------------------------------------------

def _get_gsc_access_token(aid: int) -> str | None:
    try:
        row = db.session.execute(
            text(
                "SELECT access_token FROM google_oauth_tokens "
                "WHERE account_id=:aid AND product='gsc' "
                "ORDER BY id DESC LIMIT 1"
            ),
            {"aid": aid},
        ).mappings().first()
        return row["access_token"] if row else None
    except Exception:
        return None


def _get_gsc_site_url(aid: int) -> str | None:
    try:
        row = db.session.execute(
            text(
                "SELECT setting_value AS site_url FROM account_settings "
                "WHERE account_id=:aid AND setting_key='gsc_selected_site' LIMIT 1"
            ),
            {"aid": aid},
        ).mappings().first()
        return row["site_url"] if row else None
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Data fetchers
# ---------------------------------------------------------------------------

def _fetch_gsc_queries(aid: int, days: int = 90) -> list[dict]:
    """Fetch up to 1000 organic queries from GSC for this account."""
    at = _get_gsc_access_token(aid)
    site_url = _get_gsc_site_url(aid)
    if not at or not site_url:
        return []

    end = date.today()
    start = end - timedelta(days=days)
    encoded = quote(site_url, safe="")
    url = (
        f"https://searchconsole.googleapis.com/webmasters/v3/"
        f"sites/{encoded}/searchAnalytics/query"
    )

    try:
        resp = requests.post(
            url,
            headers={"Authorization": f"Bearer {at}"},
            json={
                "startDate": str(start),
                "endDate": str(end),
                "dimensions": ["query"],
                "rowLimit": 1000,
            },
            timeout=20,
        )
    except Exception:
        current_app.logger.exception("paid_organic: GSC request failed")
        return []

    if not resp.ok:
        current_app.logger.warning(
            "paid_organic: GSC %s %s", resp.status_code, resp.text[:200]
        )
        return []

    rows = resp.json().get("rows") or []
    return [
        {
            "query": r["keys"][0],
            "clicks": int(r.get("clicks", 0)),
            "impressions": int(r.get("impressions", 0)),
            "ctr": round(float(r.get("ctr", 0)) * 100, 2),
            "position": round(float(r.get("position", 100)), 1),
        }
        for r in rows
    ]


def _fetch_paid_terms(aid: int) -> dict[str, dict]:
    """Return {normalized_query: {clicks, cost_micros, conversions}} from search_terms."""
    result: dict[str, dict] = {}
    try:
        rows = db.session.execute(
            text(
                """
                SELECT st.search_term,
                       SUM(st.clicks)      AS clicks,
                       SUM(st.cost_micros) AS cost_micros,
                       SUM(st.conversions) AS conversions
                FROM search_terms st
                JOIN ads_campaigns ac ON ac.id = st.campaign_id
                WHERE ac.account_id = :aid
                  AND st.added_as_negative = 0
                GROUP BY st.search_term
                """
            ),
            {"aid": aid},
        ).mappings().all()
        for r in rows:
            result[r["search_term"].lower().strip()] = {
                "clicks": int(r["clicks"] or 0),
                "cost_micros": int(r["cost_micros"] or 0),
                "conversions": float(r["conversions"] or 0),
            }
    except Exception:
        current_app.logger.exception("paid_organic: could not fetch paid terms")
    return result


# ---------------------------------------------------------------------------
# Core analysis
# ---------------------------------------------------------------------------

def analyze_paid_organic_gap(aid: int) -> dict[str, Any]:
    organic = _fetch_gsc_queries(aid, days=90)
    paid_map = _fetch_paid_terms(aid)

    if not organic:
        return {
            "has_gsc": False,
            "organic_query_count": 0,
            "paid_term_count": len(paid_map),
            "unnecessary_paid": [],
            "protect_organic": [],
            "paid_gap": [],
            "quick_win": [],
        }

    unnecessary_paid: list[dict] = []
    protect_organic: list[dict] = []
    paid_gap: list[dict] = []
    quick_win: list[dict] = []

    for row in organic:
        query_key = row["query"].lower().strip()
        pos = row["position"]
        impressions = row["impressions"]
        paid = paid_map.get(query_key)

        if pos <= 3.0:
            if paid:
                cost_dollars = paid["cost_micros"] / 1_000_000
                if paid["conversions"] == 0:
                    # Paying for clicks already won organically, zero return
                    monthly_savings = round(cost_dollars / 3, 2)  # 90-day cost ÷ 3
                    unnecessary_paid.append({
                        "query": row["query"],
                        "organic_position": pos,
                        "paid_clicks": paid["clicks"],
                        "paid_cost": round(cost_dollars, 2),
                        "potential_savings": monthly_savings,
                        "reason": f"Rank #{pos:.0f} organically, 0 paid conversions",
                    })
                else:
                    protect_organic.append({
                        "query": row["query"],
                        "organic_position": pos,
                        "paid_clicks": paid["clicks"],
                        "paid_conversions": paid["conversions"],
                    })
        elif pos > 10.0 and impressions >= 100 and not paid:
            estimated_monthly = int(impressions / 3 * 0.05)  # rough 5% CTR at page 1
            paid_gap.append({
                "query": row["query"],
                "impressions": impressions,
                "avg_position": pos,
                "estimated_monthly_clicks": max(estimated_monthly, 1),
            })
        elif 4.0 <= pos <= 10.0 and impressions >= 100:
            quick_win.append({
                "query": row["query"],
                "impressions": impressions,
                "avg_position": pos,
            })

    # Sort for usefulness
    unnecessary_paid.sort(key=lambda x: x["paid_cost"], reverse=True)
    paid_gap.sort(key=lambda x: x["impressions"], reverse=True)
    quick_win.sort(key=lambda x: x["impressions"], reverse=True)
    protect_organic.sort(key=lambda x: x["paid_conversions"], reverse=True)

    return {
        "has_gsc": True,
        "organic_query_count": len(organic),
        "paid_term_count": len(paid_map),
        "unnecessary_paid": unnecessary_paid[:50],
        "protect_organic": protect_organic[:50],
        "paid_gap": paid_gap[:100],
        "quick_win": quick_win[:100],
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@paid_organic_bp.get("/", endpoint="index")
@login_required
def index():
    aid = current_account_id()
    try:
        analysis = analyze_paid_organic_gap(aid)
    except Exception:
        current_app.logger.exception("paid_organic index failed")
        analysis = {
            "has_gsc": False,
            "organic_query_count": 0,
            "paid_term_count": 0,
            "unnecessary_paid": [],
            "protect_organic": [],
            "paid_gap": [],
            "quick_win": [],
        }
    return render_template("google/paid_organic_gap.html", analysis=analysis)


@paid_organic_bp.get("/data.json", endpoint="data_json")
@login_required
def data_json():
    aid = current_account_id()
    try:
        return jsonify(analyze_paid_organic_gap(aid))
    except Exception as e:
        current_app.logger.exception("paid_organic data_json failed")
        return jsonify({"error": str(e)}), 500
