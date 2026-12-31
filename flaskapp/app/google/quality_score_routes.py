# app/google/quality_score_routes.py
"""
Quality Score Doctor — sub-score breakdown with actionable improvement steps per keyword.
"""
from __future__ import annotations

import os
import requests
from flask import Blueprint, render_template, jsonify, current_app
from app.auth.utils import login_required, current_account_id

quality_score_bp = Blueprint(
    "quality_score_bp", __name__, url_prefix="/account/google/ads/quality-score"
)

# ---------------------------------------------------------------------------
# Improvement tips per sub-score and rating
# ---------------------------------------------------------------------------

QS_IMPROVEMENT_TIPS = {
    "expected_ctr": {
        "BELOW_AVERAGE": [
            "Your ads aren't getting enough clicks relative to impressions — your ad copy doesn't match searcher intent well enough.",
            "✏️ Rewrite headlines to include the exact keyword. Put it in Headline 1.",
            "🎯 Add a clear call to action — 'Get a Free Quote', 'Call Now', '24/7 Emergency Service'.",
            "📊 Check search terms — are you showing for irrelevant queries? Add negatives.",
            "🔄 Test 2–3 headline variations. The worst performer is dragging down your CTR.",
        ],
        "AVERAGE": [
            "CTR is average. Test stronger CTAs and more specific headlines to push above average.",
        ],
    },
    "ad_relevance": {
        "BELOW_AVERAGE": [
            "Google doesn't think your ad closely matches what this keyword is about.",
            "✏️ Make sure the keyword text appears in at least one headline, ideally Headline 1.",
            "🗂️ Consider moving this keyword to its own tightly-themed ad group with dedicated ad copy.",
            "🔍 If the keyword is too broad, switch to Exact or Phrase match to tighten relevance.",
        ],
        "AVERAGE": [
            "Ad relevance is average. Try including the keyword in your description line too.",
        ],
    },
    "landing_page_experience": {
        "BELOW_AVERAGE": [
            "Google's crawlers don't think your landing page closely matches this keyword.",
            "🏠 Make sure the keyword phrase appears on your landing page — in the H1 and first paragraph.",
            "⚡ Check mobile page speed — slow pages hurt LP experience score.",
            "📱 Ensure the page works well on mobile. Google weighs mobile experience heavily.",
            "🔗 Use a specific landing page, not your homepage, for high-value keywords.",
            "💡 Add trust signals near the fold: reviews, licenses, years in business.",
        ],
        "AVERAGE": [
            "LP experience is average. Add more content matching the keyword topic and improve mobile speed.",
        ],
    },
}

# QS impact on CPC: multipliers vs. baseline QS 6
# Source: Google's documented CPC formula — QS directly adjusts ad rank
QS_CPC_MULTIPLIERS = {1: 4.0, 2: 2.5, 3: 1.67, 4: 1.33, 5: 1.14, 6: 1.0,
                      7: 0.86, 8: 0.75, 9: 0.67, 10: 0.60}


def _get_access_token(aid: int):
    try:
        from app.google.token_utils import ensure_access_token
        token_info = ensure_access_token(aid)
        return token_info.get("access_token") if token_info else None
    except Exception:
        return None


def _get_customer_id(aid: int):
    from app import db
    from sqlalchemy import text
    try:
        row = db.session.execute(
            text("SELECT customer_id FROM google_ads_accounts WHERE account_id = :aid LIMIT 1"),
            {"aid": aid},
        ).mappings().first()
        return row["customer_id"] if row else None
    except Exception:
        return None


def _gaql_query(aid: int, query: str) -> list:
    access_token = _get_access_token(aid)
    customer_id = _get_customer_id(aid)
    if not access_token or not customer_id:
        return []
    cid = customer_id.replace("-", "")
    url = f"https://googleads.googleapis.com/v17/customers/{cid}/googleAds:searchStream"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "developer-token": os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN", ""),
        "Content-Type": "application/json",
    }
    login_cid = os.getenv("GOOGLE_ADS_LOGIN_CUSTOMER_ID", "")
    if login_cid:
        headers["login-customer-id"] = login_cid.replace("-", "")
    try:
        resp = requests.post(url, headers=headers, json={"query": query}, timeout=30)
        if not resp.ok:
            current_app.logger.warning("GAQL QS query failed: %s %s", resp.status_code, resp.text[:200])
            return []
        rows = []
        for batch in resp.json():
            rows.extend(batch.get("results", []))
        return rows
    except Exception:
        current_app.logger.exception("_gaql_query failed")
        return []


QS_GAQL = """
SELECT
  ad_group_criterion.criterion_id,
  ad_group_criterion.keyword.text,
  ad_group_criterion.keyword.match_type,
  ad_group_criterion.status,
  ad_group_criterion.quality_info.quality_score,
  ad_group_criterion.quality_info.search_predicted_ctr,
  ad_group_criterion.quality_info.ad_relevance,
  ad_group_criterion.quality_info.landing_page_experience,
  campaign.name,
  campaign.id,
  ad_group.name,
  metrics.impressions,
  metrics.clicks,
  metrics.cost_micros,
  metrics.conversions
FROM keyword_view
WHERE segments.date DURING LAST_30_DAYS
  AND ad_group_criterion.status != 'REMOVED'
  AND ad_group_criterion.quality_info.quality_score > 0
ORDER BY metrics.cost_micros DESC
LIMIT 500
"""

RATING_ORDER = {"BELOW_AVERAGE": 0, "AVERAGE": 1, "ABOVE_AVERAGE": 2, "UNKNOWN": 3}


def _root_cause(ctr_rating: str, relevance_rating: str, lp_rating: str) -> str:
    """Return the sub-score field name that is worst."""
    scores = {
        "expected_ctr": RATING_ORDER.get(ctr_rating, 3),
        "ad_relevance": RATING_ORDER.get(relevance_rating, 3),
        "landing_page_experience": RATING_ORDER.get(lp_rating, 3),
    }
    return min(scores, key=scores.get)


def _cpc_savings_message(avg_qs: float) -> str:
    if avg_qs <= 0:
        return ""
    current = round(avg_qs)
    target = min(current + 2, 7)
    if current >= 7 or current not in QS_CPC_MULTIPLIERS or target not in QS_CPC_MULTIPLIERS:
        return "Your average QS is solid. Keep maintaining keyword–ad–landing page alignment."
    current_mult = QS_CPC_MULTIPLIERS[current]
    target_mult = QS_CPC_MULTIPLIERS[target]
    savings_pct = round((1 - target_mult / current_mult) * 100)
    return f"Raising average QS from {current} → {target} could cut your CPC by ~{savings_pct}%."


def get_qs_improvement_plan(aid: int) -> dict:
    rows = _gaql_query(aid, QS_GAQL)
    if not rows:
        return {
            "keywords": [],
            "summary": {
                "total_low_qs": 0, "avg_qs": 0.0,
                "below_avg_ctr_count": 0, "below_avg_relevance_count": 0,
                "below_avg_lp_count": 0, "estimated_cpc_savings_pct": "",
            },
            "error": "no_data",
        }

    keywords = []
    qs_sum = 0
    qs_count = 0
    below_ctr = below_rel = below_lp = 0

    for row in rows:
        try:
            crit = row.get("adGroupCriterion", {})
            kw = crit.get("keyword", {})
            qi = crit.get("qualityInfo", {})
            camp = row.get("campaign", {})
            ag = row.get("adGroup", {})
            metrics = row.get("metrics", {})

            qs = int(qi.get("qualityScore") or 0)
            if qs <= 0:
                continue

            ctr_rating = str(qi.get("searchPredictedCtr", "UNKNOWN")).replace("QUALITY_SCORE_BUCKET_", "")
            rel_rating = str(qi.get("adRelevance", "UNKNOWN")).replace("QUALITY_SCORE_BUCKET_", "")
            lp_rating = str(qi.get("landingPageExperience", "UNKNOWN")).replace("QUALITY_SCORE_BUCKET_", "")

            qs_sum += qs
            qs_count += 1
            if ctr_rating == "BELOW_AVERAGE":
                below_ctr += 1
            if rel_rating == "BELOW_AVERAGE":
                below_rel += 1
            if lp_rating == "BELOW_AVERAGE":
                below_lp += 1

            if qs >= 7:
                continue  # only return low-QS keywords

            root = _root_cause(ctr_rating, rel_rating, lp_rating)
            steps = []
            for field, rating in [
                ("expected_ctr", ctr_rating),
                ("ad_relevance", rel_rating),
                ("landing_page_experience", lp_rating),
            ]:
                tips = QS_IMPROVEMENT_TIPS.get(field, {}).get(rating, [])
                steps.extend(tips)

            cost_micros = int(metrics.get("costMicros") or 0)
            keywords.append({
                "text": kw.get("text", ""),
                "match_type": str(kw.get("matchType", "")).replace("_", " ").title(),
                "quality_score": qs,
                "search_predicted_ctr": ctr_rating,
                "ad_relevance": rel_rating,
                "landing_page_experience": lp_rating,
                "campaign_name": camp.get("name", ""),
                "ad_group_name": ag.get("name", ""),
                "impressions": int(metrics.get("impressions") or 0),
                "clicks": int(metrics.get("clicks") or 0),
                "cost": round(cost_micros / 1_000_000, 2),
                "conversions": float(metrics.get("conversions") or 0),
                "root_cause": root,
                "improvement_steps": steps,
            })
        except Exception:
            continue

    avg_qs = round(qs_sum / qs_count, 1) if qs_count else 0.0
    keywords.sort(key=lambda k: k["quality_score"])

    return {
        "keywords": keywords,
        "summary": {
            "total_low_qs": len(keywords),
            "avg_qs": avg_qs,
            "below_avg_ctr_count": below_ctr,
            "below_avg_relevance_count": below_rel,
            "below_avg_lp_count": below_lp,
            "estimated_cpc_savings_pct": _cpc_savings_message(avg_qs),
        },
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@quality_score_bp.get("/", endpoint="index")
@login_required
def index():
    aid = current_account_id()
    plan = get_qs_improvement_plan(aid)
    return render_template("google/quality_score.html", plan=plan)


@quality_score_bp.get("/data.json", endpoint="data_json")
@login_required
def data_json():
    aid = current_account_id()
    return jsonify(get_qs_improvement_plan(aid))
