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
        # Fix: gads_stats_daily has no account_id — join through ads_campaigns
        row = db.session.execute(text("""
            SELECT
                SUM(d.cost_micros)  AS cost,
                SUM(d.conversions)  AS convs,
                SUM(d.clicks)       AS clicks,
                SUM(d.impressions)  AS impr
            FROM gads_stats_daily d
            JOIN ads_campaigns c ON c.id = d.entity_id
            WHERE c.account_id = :aid
              AND d.entity_type = 'campaign'
              AND d.date >= :since
        """), {"aid": aid, "since": since}).fetchone()

        if not row or row[0] is None:
            return {"connected": False}

        spend   = float(row[0] or 0) / 1_000_000
        convs   = float(row[1] or 0)
        clicks  = int(row[2] or 0)
        impr    = int(row[3] or 0)
        cpa     = round(spend / convs, 2) if convs > 0 else None
        ctr     = round((clicks / impr * 100), 1) if impr > 0 else 0

        # Zero-conversion campaigns with meaningful spend
        dead = db.session.execute(text("""
            SELECT COUNT(*) FROM (
                SELECT d.entity_id
                FROM gads_stats_daily d
                JOIN ads_campaigns c ON c.id = d.entity_id
                WHERE c.account_id = :aid
                  AND d.entity_type = 'campaign'
                  AND d.date >= :since
                GROUP BY d.entity_id
                HAVING SUM(d.cost_micros) > 5000000 AND SUM(d.conversions) = 0
            ) z
        """), {"aid": aid, "since": since}).scalar() or 0

        # Pacing: campaigns spending > 120% or < 80% of expected this month
        import calendar
        today = _now().date()
        month_start = today.replace(day=1)
        days_elapsed = max((today - month_start).days + 1, 1)
        days_in_month = calendar.monthrange(today.year, today.month)[1]
        pacing_issues = db.session.execute(text("""
            SELECT COUNT(*) FROM (
                SELECT
                    c.id,
                    SUM(d.cost_micros)/1000000 AS actual_spend,
                    c.daily_budget * :days_elapsed AS expected_spend
                FROM gads_stats_daily d
                JOIN ads_campaigns c ON c.id = d.entity_id
                WHERE c.account_id = :aid
                  AND d.entity_type = 'campaign'
                  AND d.date >= :month_start
                  AND c.daily_budget > 0
                GROUP BY c.id, c.daily_budget
                HAVING actual_spend / NULLIF(expected_spend, 0) > 1.2
                    OR actual_spend / NULLIF(expected_spend, 0) < 0.8
            ) p
        """), {"aid": aid, "days_elapsed": days_elapsed, "month_start": str(month_start)}).scalar() or 0

        # Wasted search terms: spent $5+ with 0 conversions, not yet negated
        wasted_terms = 0
        wasted_spend = 0.0
        try:
            w = db.session.execute(text("""
                SELECT COUNT(*) as n, COALESCE(SUM(st.cost_micros),0)/1000000 as waste
                FROM search_terms st
                JOIN ads_campaigns c ON c.id = st.campaign_id
                WHERE c.account_id = :aid
                  AND st.conversions = 0
                  AND st.added_as_negative = 0
                  AND st.cost_micros > 5000000
            """), {"aid": aid}).fetchone()
            if w:
                wasted_terms = int(w[0] or 0)
                wasted_spend = round(float(w[1] or 0), 2)
        except Exception:
            pass

        # Stale questionnaires blocking optimizations
        stale_q = 0
        try:
            stale_q = db.session.execute(text("""
                SELECT COUNT(*) FROM account_questionnaire
                WHERE account_id = :aid AND status = 'sent'
                  AND email_sent_at < DATE_SUB(NOW(), INTERVAL 3 DAY)
            """), {"aid": aid}).scalar() or 0
        except Exception:
            pass

        health = "healthy"
        if convs == 0 and spend > 50:
            health = "critical"
        elif dead > 0 or pacing_issues > 0 or wasted_spend > 100:
            health = "attention"

        return {
            "connected": True,
            "spend": round(spend, 2),
            "conversions": int(convs),
            "clicks": clicks,
            "cpa": cpa,
            "ctr": ctr,
            "dead_campaigns": int(dead),
            "pacing_issues": int(pacing_issues),
            "wasted_terms": wasted_terms,
            "wasted_spend": wasted_spend,
            "stale_questionnaires": int(stale_q),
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
        leads_30 = db.session.execute(text("""
            SELECT COUNT(*) FROM glsa_leads
            WHERE account_id = :aid AND lead_ts >= :since
        """), {"aid": aid, "since": since}).scalar() or 0

        total = db.session.execute(text("""
            SELECT COUNT(*) FROM glsa_leads WHERE account_id = :aid
        """), {"aid": aid}).scalar() or 0

        if total == 0:
            return {"connected": False}

        # Disputed leads pending resolution
        disputes = 0
        try:
            disputes = db.session.execute(text("""
                SELECT COUNT(*) FROM glsa_leads
                WHERE account_id = :aid AND status = 'disputed'
            """), {"aid": aid}).scalar() or 0
        except Exception:
            pass

        health = "critical" if disputes > 2 else ("attention" if disputes > 0 or leads_30 == 0 else "healthy")
        return {
            "connected": True,
            "leads_30d": int(leads_30),
            "disputes": int(disputes),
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

        # Days since last GMB post
        days_since_post = None
        try:
            last_post = db.session.execute(text("""
                SELECT MAX(created_at) FROM gmb_posts WHERE account_id = :aid
            """), {"aid": aid}).scalar()
            if last_post:
                days_since_post = (_now() - last_post).days
        except Exception:
            pass

        health = "critical" if unanswered >= 5 else (
            "attention" if unanswered > 0 or (days_since_post and days_since_post > 14)
            else "healthy"
        )
        return {
            "connected": True,
            "unanswered": int(unanswered),
            "total": int(total),
            "avg_rating": avg_rating,
            "days_since_post": days_since_post,
            "health": health,
        }
    except Exception as exc:
        current_app.logger.debug("CC gmb error: %s", exc)
        return {"connected": False}


def _seo_summary(aid: int) -> dict:
    try:
        # Check GSC connection
        gsc_connected = db.session.execute(text("""
            SELECT COUNT(*) FROM google_oauth_tokens
            WHERE account_id = :aid AND product = 'gsc'
        """), {"aid": aid}).scalar() or 0

        if not gsc_connected:
            return {"connected": False}

        since = _days_ago(30)

        # GSC organic clicks and avg position from stored data
        gsc_row = db.session.execute(text("""
            SELECT SUM(clicks) AS clicks, AVG(position) AS avg_pos
            FROM seo_keyword_positions
            WHERE account_id = :aid AND date >= :since
        """), {"aid": aid, "since": since}).fetchone()

        clicks  = int(gsc_row[0] or 0) if gsc_row and gsc_row[0] is not None else None
        avg_pos = round(float(gsc_row[1]), 1) if gsc_row and gsc_row[1] else None

        # Stale WP pages (not updated > 180 days)
        stale_pages = 0
        try:
            stale_pages = db.session.execute(text("""
                SELECT COUNT(*) FROM wp_posts
                WHERE account_id = :aid
                  AND post_status = 'publish'
                  AND DATEDIFF(NOW(), post_modified) > 180
            """), {"aid": aid}).scalar() or 0
        except Exception:
            pass

        health = "attention" if stale_pages > 5 else "healthy"
        if avg_pos and avg_pos > 30:
            health = "attention"

        return {
            "connected": True,
            "gsc_clicks": clicks,
            "avg_position": avg_pos,
            "stale_pages": int(stale_pages),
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

    # ── Google Ads ─────────────────────────────────────────────────────────
    if gads.get("connected"):
        if gads.get("health") == "critical":
            alerts.append({
                "level": "critical", "icon": "fa-triangle-exclamation",
                "text": f"Google Ads spent ${gads.get('spend', 0):,.0f} with zero conversions in 30 days.",
                "cta": "Check Conversion Tracking", "url": "pacing_bp.pacing_index",
            })

        if gads.get("dead_campaigns", 0) > 0:
            n = gads["dead_campaigns"]
            alerts.append({
                "level": "warning", "icon": "fa-fire",
                "text": f"{n} campaign{'s' if n > 1 else ''} spent budget with zero conversions — wasted spend.",
                "cta": "Optimize Budget", "url": "budget_realloc_bp.budget_optimizer_index",
            })

        if gads.get("pacing_issues", 0) > 0:
            n = gads["pacing_issues"]
            alerts.append({
                "level": "warning", "icon": "fa-gauge-high",
                "text": f"{n} campaign{'s' if n > 1 else ''} {'are' if n > 1 else 'is'} off budget pace this month.",
                "cta": "Review Pacing", "url": "pacing_bp.pacing_index",
            })

        if gads.get("wasted_spend", 0) > 100:
            alerts.append({
                "level": "warning", "icon": "fa-filter",
                "text": f"${gads['wasted_spend']:,.0f} spent on {gads.get('wasted_terms', 0)} search terms with zero conversions — add as negatives.",
                "cta": "Block Wasters", "url": "keyword_promotion_bp.keyword_opportunities",
            })

        if gads.get("stale_questionnaires", 0) > 0:
            alerts.append({
                "level": "info", "icon": "fa-circle-question",
                "text": "An optimization questionnaire hasn't been answered — some actions are paused.",
                "cta": "Complete Profile", "url": "account_bp.account_index",
            })

    # ── Pending AI actions ─────────────────────────────────────────────────
    if pending_actions > 0:
        alerts.append({
            "level": "info", "icon": "fa-bolt",
            "text": f"{pending_actions} AI recommendation{'s' if pending_actions > 1 else ''} waiting for your approval.",
            "cta": "Review Now", "url": "mobile_actions_bp.review_index",
        })

    # ── Google Business Profile ────────────────────────────────────────────
    if gmb.get("connected"):
        if gmb.get("unanswered", 0) > 0:
            n = gmb["unanswered"]
            alerts.append({
                "level": "critical" if n >= 5 else "warning", "icon": "fa-star-half-stroke",
                "text": f"{n} Google review{'s' if n > 1 else ''} need{'s' if n == 1 else ''} a reply.",
                "cta": "Reply Now", "url": "gmb_bp.reviews",
            })
        if gmb.get("days_since_post") and gmb["days_since_post"] > 14:
            alerts.append({
                "level": "warning", "icon": "fa-calendar-xmark",
                "text": f"No Google Business post in {gmb['days_since_post']} days — post weekly to stay active.",
                "cta": "Create Post", "url": "gmb_bp.posts",
            })

    # ── Local Services Ads ─────────────────────────────────────────────────
    if lsa.get("connected") and lsa.get("disputes", 0) > 0:
        n = lsa["disputes"]
        alerts.append({
            "level": "critical" if n > 2 else "warning", "icon": "fa-gavel",
            "text": f"{n} LSA lead dispute{'s' if n > 1 else ''} pending — dispute resolution has deadlines.",
            "cta": "Resolve Disputes", "url": "glsa_bp.index",
        })

    # ── SEO ────────────────────────────────────────────────────────────────
    if seo.get("connected"):
        if seo.get("stale_pages", 0) > 5:
            alerts.append({
                "level": "warning", "icon": "fa-clock-rotate-left",
                "text": f"{seo['stale_pages']} pages haven't been updated in 6+ months — Google favors fresh content.",
                "cta": "Refresh Content", "url": "wp_bp.freshness",
            })

    # ── Facebook ───────────────────────────────────────────────────────────
    if fb.get("connected") and fb.get("spend", 0) > 50 and fb.get("leads", 0) == 0:
        alerts.append({
            "level": "warning", "icon": "fa-facebook",
            "text": f"Facebook Ads spent ${fb['spend']:,.0f} with no recorded leads this month.",
            "cta": "Review FB Campaigns", "url": "fbads_bp.index",
        })

    # Sort: critical → warning → info
    order = {"critical": 0, "warning": 1, "info": 2}
    return sorted(alerts, key=lambda a: order.get(a["level"], 3))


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
