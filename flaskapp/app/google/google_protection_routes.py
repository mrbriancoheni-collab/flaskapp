from flask import Blueprint, render_template, jsonify
from flask_login import login_required
import requests
import os

from app import db
from app.auth.utils import current_account_id
from sqlalchemy import text

google_protection_bp = Blueprint(
    "google_protection_bp", __name__, url_prefix="/account/google/ads/google-check"
)

# ---------------------------------------------------------------------------
# Trust matrix
# ---------------------------------------------------------------------------

RECOMMENDATION_TRUST = {
    "KEYWORD": ("high", "usually_good", "Adding relevant keywords typically helps performance.", False, True),
    "ENHANCED_CPC_OPT_IN": ("medium", "review", "Enhanced CPC gives Google more bid control. Only if conversion tracking is solid.", True, False),
    "TARGET_CPA_OPT_IN": ("medium", "review", "Smart bidding can work well but needs 30+ conversions/month to be reliable.", True, False),
    "MAXIMIZE_CONVERSIONS_OPT_IN": ("low", "google_benefits", "Maximize Conversions removes your CPC cap. Can spike costs with no CPA guarantee.", True, False),
    "MAXIMIZE_CONVERSION_VALUE_OPT_IN": ("low", "google_benefits", "Like Maximize Conversions but optimizes for conversion value. High spend risk.", True, False),
    "UPGRADE_SMART_SHOPPING_CAMPAIGN_TO_PERFORMANCE_MAX": ("low", "google_benefits", "PMax replaces Shopping with a black box. You lose keyword-level visibility.", True, False),
    "PERFORMANCE_MAX_OPT_IN": ("low", "google_benefits", "PMax gives Google full control over placements, targeting, and bidding. Hard to audit.", True, False),
    "EXPAND_MATCH_TARGET_OPT_IN": ("low", "google_benefits", "Broad match + Smart Bidding dramatically increases Google's impression volume and your spend.", True, False),
    "MIGRATE_DYN_SEARCH_ADS_CAMPAIGN_TO_PERFORMANCE_MAX": ("low", "google_benefits", "DSA to PMax loses you keyword visibility and negative control.", True, False),
    "RESPONSIVE_SEARCH_AD": ("high", "usually_good", "Adding more RSA headlines gives Google more to test. Legitimate improvement.", False, True),
    "IMPROVE_GOOGLE_TAG_COVERAGE": ("high", "usually_good", "Better conversion tracking benefits your campaigns.", False, True),
    "SITELINK_ASSET": ("high", "usually_good", "Sitelinks typically improve CTR and Quality Score.", False, True),
    "CALLOUT_ASSET": ("high", "usually_good", "Callouts add trust signals to your ads.", False, True),
    "CALL_ASSET": ("high", "usually_good", "Call assets are valuable for service businesses.", False, True),
    "DISPLAY_EXPANSION_OPT_IN": ("low", "google_benefits", "Display expansion puts your Search ads on the Display Network. Usually poor ROI for service businesses.", True, False),
    "TARGET_ROAS_OPT_IN": ("medium", "review", "tROAS can work well if you have conversion value data. Needs 50+ conversions/month.", True, False),
    "RAISE_TARGET_CPA_BID_TOO_LOW": ("low", "google_benefits", "Google wants a higher CPA target — this increases their revenue. Verify your current CPA is actually limiting volume.", True, False),
    "LOWER_TARGET_ROAS": ("low", "google_benefits", "Lowering your ROAS target lets Google spend more. Only do this if you genuinely have headroom.", True, False),
    "FORECASTING_CAMPAIGN_BUDGET": ("medium", "review", "Increasing budget can be right if you're budget-limited. Verify IS Lost to Budget first.", True, True),
    "SHOPPING_FIX_DISAPPROVED_PRODUCTS": ("high", "usually_good", "Fixing disapproved products is always worth doing.", False, True),
    "UPGRADE_LOCAL_CAMPAIGN_TO_PERFORMANCE_MAX": ("low", "google_benefits", "Local to PMax loses precise geo controls.", True, False),
}

VERDICT_ORDER = {"google_benefits": 0, "review": 1, "usually_good": 2}
VERDICT_LABELS = {
    "usually_good": ("green", "Worth Doing"),
    "review": ("amber", "Review First"),
    "google_benefits": ("red", "Google Wins, Not You"),
}

# ---------------------------------------------------------------------------
# API helpers
# ---------------------------------------------------------------------------

def _get_gads_creds(aid):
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


def _gaql(aid, query):
    cid, at = _get_gads_creds(aid)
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
            return []
        rows = []
        for batch in r.json():
            rows.extend(batch.get("results", []))
        return rows
    except Exception:
        return []


def _get_recommendations(aid):
    cid, at = _get_gads_creds(aid)
    if not cid or not at:
        return []
    url = f"https://googleads.googleapis.com/v17/customers/{cid}/recommendations"
    hdrs = {
        "Authorization": f"Bearer {at}",
        "developer-token": os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN", ""),
    }
    login = os.getenv("GOOGLE_ADS_LOGIN_CUSTOMER_ID", "")
    if login:
        hdrs["login-customer-id"] = login.replace("-", "")
    try:
        r = requests.get(url, headers=hdrs, timeout=20)
        if not r.ok:
            return []
        return r.json().get("results", [])
    except Exception:
        return []


# ---------------------------------------------------------------------------
# Analysis functions
# ---------------------------------------------------------------------------

def score_recommendations(aid: int) -> dict:
    raw = _get_recommendations(aid)
    if raw is None:
        raw = []

    scored = []
    for rec in raw:
        rec_type = rec.get("type", "UNKNOWN")
        trust = RECOMMENDATION_TRUST.get(
            rec_type,
            ("medium", "review", "Unknown recommendation type. Review before applying.", False, False),
        )
        trust_level, verdict, plain_english, google_wins, you_win = trust
        color, label = VERDICT_LABELS.get(verdict, ("gray", verdict))

        campaign_name = ""
        campaign_res = rec.get("campaign", "")
        if campaign_res:
            campaign_name = campaign_res.split("/")[-1] if "/" in campaign_res else campaign_res

        impact_str = ""
        impact = rec.get("impact")
        if impact:
            base = impact.get("baseMetrics", {})
            pot = impact.get("potentialMetrics", {})
            if base or pot:
                impact_str = str(impact)

        scored.append({
            "type": rec_type,
            "resource_name": rec.get("resourceName", ""),
            "trust_level": trust_level,
            "verdict": verdict,
            "verdict_label": label,
            "verdict_color": color,
            "plain_english": plain_english,
            "google_wins": google_wins,
            "you_win": you_win,
            "campaign_name": campaign_name,
            "impact": impact_str,
        })

    scored.sort(key=lambda x: VERDICT_ORDER.get(x["verdict"], 99))

    google_benefits_count = sum(1 for r in scored if r["verdict"] == "google_benefits")
    usually_good_count = sum(1 for r in scored if r["verdict"] == "usually_good")
    review_count = sum(1 for r in scored if r["verdict"] == "review")

    return {
        "has_data": len(scored) > 0,
        "total": len(scored),
        "google_benefits_count": google_benefits_count,
        "usually_good_count": usually_good_count,
        "review_count": review_count,
        "recommendations": scored,
    }


PMAX_CAMPAIGN_QUERY = """
SELECT
  campaign.id,
  campaign.name,
  campaign.advertising_channel_type,
  campaign.status,
  metrics.cost_micros,
  metrics.conversions,
  metrics.clicks
FROM campaign
WHERE segments.date DURING LAST_30_DAYS
  AND campaign.status = 'ENABLED'
"""


def analyze_pmax_impact(aid: int) -> dict:
    rows = _gaql(aid, PMAX_CAMPAIGN_QUERY)

    pmax_campaigns = []
    search_campaigns = []

    campaign_totals = {}
    for row in rows:
        c = row.get("campaign", {})
        m = row.get("metrics", {})
        cid = c.get("id", "")
        if cid not in campaign_totals:
            campaign_totals[cid] = {
                "id": cid,
                "name": c.get("name", ""),
                "type": c.get("advertisingChannelType", ""),
                "cost_micros": 0,
                "conversions": 0.0,
                "clicks": 0,
            }
        campaign_totals[cid]["cost_micros"] += int(m.get("costMicros", 0))
        campaign_totals[cid]["conversions"] += float(m.get("conversions", 0))
        campaign_totals[cid]["clicks"] += int(m.get("clicks", 0))

    for cdata in campaign_totals.values():
        cost = cdata["cost_micros"] / 1_000_000
        cpa = cost / cdata["conversions"] if cdata["conversions"] > 0 else None
        entry = {**cdata, "cost": round(cost, 2), "cpa": round(cpa, 2) if cpa else None}
        if cdata["type"] == "PERFORMANCE_MAX":
            pmax_campaigns.append(entry)
        elif cdata["type"] == "SEARCH":
            search_campaigns.append(entry)

    pmax_spend = sum(c["cost"] for c in pmax_campaigns)
    search_spend = sum(c["cost"] for c in search_campaigns)
    total_spend = pmax_spend + search_spend
    pmax_share = (pmax_spend / total_spend * 100) if total_spend > 0 else 0

    pmax_conv = sum(c["conversions"] for c in pmax_campaigns)
    search_conv = sum(c["conversions"] for c in search_campaigns)
    pmax_cpa = round(pmax_spend / pmax_conv, 2) if pmax_conv > 0 else None
    search_cpa = round(search_spend / search_conv, 2) if search_conv > 0 else None

    has_pmax = len(pmax_campaigns) > 0
    if not has_pmax:
        verdict = "no_pmax"
        recommendation = "No PMax campaigns detected. You have full visibility and control."
    elif pmax_share > 60:
        verdict = "pmax_dominant"
        recommendation = (
            f"PMax is consuming {pmax_share:.0f}% of your budget with limited visibility. "
            "Consider capping PMax budget and protecting Search campaigns."
        )
    elif pmax_share >= 20:
        verdict = "balanced"
        recommendation = "PMax is active. Monitor whether it's cannibalizing Search conversions."
    else:
        verdict = "search_dominant"
        recommendation = "PMax is not a major factor. Your Search campaigns control most spend."

    return {
        "has_pmax": has_pmax,
        "pmax_campaigns": pmax_campaigns,
        "search_campaigns": search_campaigns,
        "pmax_spend": round(pmax_spend, 2),
        "search_spend": round(search_spend, 2),
        "pmax_share": round(pmax_share, 1),
        "search_share": round(100 - pmax_share, 1),
        "pmax_cpa": pmax_cpa,
        "search_cpa": search_cpa,
        "verdict": verdict,
        "recommendation": recommendation,
    }


BRAND_SEARCH_QUERY = """
SELECT
  campaign.name,
  campaign.advertising_channel_type,
  search_term_view.search_term,
  metrics.cost_micros,
  metrics.impressions
FROM search_term_view
WHERE segments.date DURING LAST_30_DAYS
  AND campaign.advertising_channel_type = 'PERFORMANCE_MAX'
"""


def check_brand_bidding(aid: int) -> dict:
    try:
        from app.models import AccountProfile
        profile = db.session.execute(
            text("SELECT business_name FROM account_profiles WHERE account_id=:aid LIMIT 1"),
            {"aid": aid},
        ).mappings().first()
        brand_name = profile["business_name"].strip().lower() if profile and profile["business_name"] else None
    except Exception:
        brand_name = None

    if not brand_name:
        return {"has_data": False, "brand_name": None, "brand_terms": [], "brand_impressions_in_pmax": 0, "brand_spend_in_pmax": 0.0}

    rows = _gaql(aid, BRAND_SEARCH_QUERY)
    brand_terms = []
    total_impressions = 0
    total_spend = 0.0

    for row in rows:
        term = row.get("searchTermView", {}).get("searchTerm", "").lower()
        m = row.get("metrics", {})
        if brand_name in term:
            impr = int(m.get("impressions", 0))
            cost = int(m.get("costMicros", 0)) / 1_000_000
            brand_terms.append({"term": term, "impressions": impr, "cost": round(cost, 2)})
            total_impressions += impr
            total_spend += cost

    brand_terms.sort(key=lambda x: x["impressions"], reverse=True)

    return {
        "has_data": True,
        "brand_name": brand_name.title(),
        "brand_terms": brand_terms,
        "brand_impressions_in_pmax": total_impressions,
        "brand_spend_in_pmax": round(total_spend, 2),
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@google_protection_bp.get("/", endpoint="protection_index")
@login_required
def protection_page():
    aid = current_account_id()
    return render_template(
        "google/google_protection.html",
        recommendations=score_recommendations(aid),
        pmax=analyze_pmax_impact(aid),
        brand=check_brand_bidding(aid),
    )


@google_protection_bp.get("/data.json", endpoint="protection_data")
@login_required
def protection_data():
    aid = current_account_id()
    return jsonify(
        recommendations=score_recommendations(aid),
        pmax=analyze_pmax_impact(aid),
        brand=check_brand_bidding(aid),
    )
