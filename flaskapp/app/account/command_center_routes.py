"""
Command Center — unified health dashboard across all Grittie tools.
Blueprint: command_center_bp, url_prefix /account/command-center
"""
from __future__ import annotations

import datetime as _dt
from flask import Blueprint, render_template, jsonify, current_app
from flask_login import login_required
from sqlalchemy import text

from app.auth.utils import current_account_id
from app.extensions import db

command_center_bp = Blueprint(
    "command_center_bp",
    __name__,
    url_prefix="/account/command-center",
)


def _now() -> _dt.datetime:
    return _dt.datetime.utcnow()


def _days_ago(n: int) -> _dt.date:
    return (_now() - _dt.timedelta(days=n)).date()


# ---------------------------------------------------------------------------
# Data helpers — each returns a dict, never raises
# ---------------------------------------------------------------------------

def _google_ads_summary(aid: int) -> dict:
    try:
        since = _days_ago(30)
        row = db.session.execute(text("""
            SELECT
                SUM(cost_micros)   AS cost,
                SUM(conversions)   AS convs,
                SUM(clicks)        AS clicks,
                SUM(impressions)   AS impr
            FROM gads_stats_daily
            WHERE account_id = :aid
              AND entity_type = 'account'
              AND date >= :since
        """), {"aid": aid, "since": since}).fetchone()

        if not row or row[0] is None:
            return {"connected": False}

        spend   = float(row[0] or 0) / 1_000_000
        convs   = float(row[1] or 0)
        clicks  = int(row[2] or 0)
        impr    = int(row[3] or 0)
        cpa     = round(spend / convs, 2) if convs > 0 else None
        ctr     = round((clicks / impr * 100), 1) if impr > 0 else 0

        # Zero-conversion campaigns with spend — count them as alerts
        dead = db.session.execute(text("""
            SELECT COUNT(DISTINCT entity_id)
            FROM gads_stats_daily
            WHERE account_id = :aid
              AND entity_type = 'campaign'
              AND date >= :since
            GROUP BY entity_id
            HAVING SUM(cost_micros) > 0 AND SUM(conversions) = 0
        """), {"aid": aid, "since": since}).scalar() or 0

        health = "healthy"
        if convs == 0 and spend > 0:
            health = "critical"
        elif dead > 0:
            health = "attention"

        return {
            "connected": True,
            "spend": round(spend, 2),
            "conversions": int(convs),
            "clicks": clicks,
            "cpa": cpa,
            "ctr": ctr,
            "dead_campaigns": int(dead),
            "health": health,
        }
    except Exception as exc:
        current_app.logger.debug("CC gads error: %s", exc)
        return {"connected": False}


def _facebook_summary(aid: int) -> dict:
    try:
        since = _days_ago(30)
        row = db.session.execute(text("""
            SELECT
                SUM(CAST(spend AS DECIMAL(12,2))) AS spend,
                SUM(leads)        AS leads,
                SUM(clicks)       AS clicks,
                SUM(conversions)  AS convs
            FROM fb_daily_insights
            WHERE account_id = :aid AND date >= :since
        """), {"aid": aid, "since": since}).fetchone()

        if not row or row[0] is None:
            return {"connected": False}

        spend = float(row[0] or 0)
        leads = int(row[1] or 0)
        convs = int(row[2] or 0)  # note: index 3 is convs
        cpl   = round(spend / leads, 2) if leads > 0 else None

        health = "healthy"
        if spend > 0 and leads == 0:
            health = "attention"

        return {
            "connected": True,
            "spend": round(spend, 2),
            "leads": leads,
            "cpl": cpl,
            "health": health,
        }
    except Exception as exc:
        current_app.logger.debug("CC fb error: %s", exc)
        return {"connected": False}


def _lsa_summary(aid: int) -> dict:
    try:
        since = _days_ago(30)
        # leads in the last 30 days
        leads_30 = db.session.execute(text("""
            SELECT COUNT(*)
            FROM glsa_leads
            WHERE account_id = :aid AND lead_ts >= :since
        """), {"aid": aid, "since": since}).scalar() or 0

        # total leads all-time
        total = db.session.execute(text("""
            SELECT COUNT(*) FROM glsa_leads WHERE account_id = :aid
        """), {"aid": aid}).scalar() or 0

        if total == 0:
            return {"connected": False}

        health = "healthy" if leads_30 > 0 else "attention"
        return {
            "connected": True,
            "leads_30d": int(leads_30),
            "health": health,
        }
    except Exception as exc:
        current_app.logger.debug("CC lsa error: %s", exc)
        return {"connected": False}


def _gmb_summary(aid: int) -> dict:
    try:
        unanswered = db.session.execute(text("""
            SELECT COUNT(*) FROM gmb_reviews
            WHERE account_id = :aid AND (response IS NULL OR response = '')
        """), {"aid": aid}).scalar() or 0

        total = db.session.execute(text("""
            SELECT COUNT(*) FROM gmb_reviews WHERE account_id = :aid
        """), {"aid": aid}).scalar() or 0

        if total == 0:
            return {"connected": False}

        avg_rating_row = db.session.execute(text("""
            SELECT AVG(CAST(rating AS DECIMAL(3,1)))
            FROM gmb_reviews
            WHERE account_id = :aid AND rating IS NOT NULL
        """), {"aid": aid}).scalar()

        avg_rating = round(float(avg_rating_row), 1) if avg_rating_row else None

        health = "critical" if unanswered >= 5 else ("attention" if unanswered > 0 else "healthy")
        return {
            "connected": True,
            "unanswered": int(unanswered),
            "total": int(total),
            "avg_rating": avg_rating,
            "health": health,
        }
    except Exception as exc:
        current_app.logger.debug("CC gmb error: %s", exc)
        return {"connected": False}


def _seo_summary(aid: int) -> dict:
    try:
        row = db.session.execute(text("""
            SELECT health_score, gsc_clicks, gsc_avg_position, broken_links_count
            FROM seo_health_snapshots
            WHERE account_id = :aid
            ORDER BY created_at DESC
            LIMIT 1
        """), {"aid": aid}).fetchone()

        if not row:
            return {"connected": False}

        score  = int(row[0] or 0)
        clicks = int(row[1] or 0) if row[1] is not None else None
        avg_pos = round(float(row[2]), 1) if row[2] else None
        broken = int(row[3] or 0)

        health = "critical" if score < 50 else ("attention" if score < 75 else "healthy")
        return {
            "connected": True,
            "health_score": score,
            "gsc_clicks": clicks,
            "avg_position": avg_pos,
            "broken_links": broken,
            "health": health,
        }
    except Exception as exc:
        current_app.logger.debug("CC seo error: %s", exc)
        return {"connected": False}


def _ai_actions_pending(aid: int) -> int:
    try:
        return int(db.session.execute(text("""
            SELECT COUNT(*) FROM ai_actions
            WHERE account_id = :aid AND status = 'pending'
        """), {"aid": aid}).scalar() or 0)
    except Exception:
        return 0


def _build_alerts(gads: dict, fb: dict, lsa: dict, gmb: dict, seo: dict, pending_actions: int) -> list:
    alerts = []

    if gads.get("connected"):
        if gads.get("health") == "critical":
            alerts.append({
                "level": "critical",
                "icon": "fa-triangle-exclamation",
                "text": "Google Ads is spending but generating zero conversions in the last 30 days.",
                "cta": "Review Campaigns",
                "url": "google_bp.ads_performance",
            })
        elif gads.get("dead_campaigns", 0) > 0:
            n = gads["dead_campaigns"]
            alerts.append({
                "level": "warning",
                "icon": "fa-fire",
                "text": f"{n} campaign{'s' if n > 1 else ''} spent budget with zero conversions this month.",
                "cta": "Optimize Budget",
                "url": "budget_realloc_bp.budget_optimizer_index",
            })

    if gmb.get("connected") and gmb.get("unanswered", 0) > 0:
        n = gmb["unanswered"]
        alerts.append({
            "level": "warning" if n < 5 else "critical",
            "icon": "fa-star-half-stroke",
            "text": f"{n} Google review{'s' if n > 1 else ''} waiting for a reply.",
            "cta": "Reply Now",
            "url": "gmb_bp.reviews",
        })

    if pending_actions > 0:
        alerts.append({
            "level": "info",
            "icon": "fa-bolt",
            "text": f"{pending_actions} AI recommendation{'s' if pending_actions > 1 else ''} waiting for your approval.",
            "cta": "Review Actions",
            "url": "mobile_actions_bp.review_index",
        })

    if seo.get("connected") and seo.get("broken_links", 0) > 0:
        alerts.append({
            "level": "warning",
            "icon": "fa-link-slash",
            "text": f"{seo['broken_links']} broken link{'s' if seo['broken_links'] > 1 else ''} found on your website.",
            "cta": "View SEO Report",
            "url": "seo_bp.index",
        })

    return alerts


def _cross_channel_roi(gads: dict, fb: dict, lsa: dict) -> dict:
    total_spend = 0.0
    total_leads = 0

    if gads.get("connected"):
        total_spend += gads.get("spend", 0)
        total_leads += gads.get("conversions", 0)

    if fb.get("connected"):
        total_spend += fb.get("spend", 0)
        total_leads += fb.get("leads", 0)

    if lsa.get("connected"):
        total_leads += lsa.get("leads_30d", 0)

    blended_cpa = round(total_spend / total_leads, 2) if total_leads > 0 else None

    return {
        "total_spend": round(total_spend, 2),
        "total_leads": total_leads,
        "blended_cpa": blended_cpa,
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@command_center_bp.route("/", methods=["GET"], endpoint="index")
@login_required
def index():
    aid = current_account_id()

    gads     = _google_ads_summary(aid)
    fb       = _facebook_summary(aid)
    lsa      = _lsa_summary(aid)
    gmb      = _gmb_summary(aid)
    seo      = _seo_summary(aid)
    pending  = _ai_actions_pending(aid)
    alerts   = _build_alerts(gads, fb, lsa, gmb, seo, pending)
    roi      = _cross_channel_roi(gads, fb, lsa)

    return render_template(
        "account/command_center.html",
        gads=gads,
        fb=fb,
        lsa=lsa,
        gmb=gmb,
        seo=seo,
        pending_actions=pending,
        alerts=alerts,
        roi=roi,
    )
