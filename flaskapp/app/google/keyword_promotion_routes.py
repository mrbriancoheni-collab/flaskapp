# app/google/keyword_promotion_routes.py
"""
Keyword Opportunities — search term promotion and negative keyword workflow.

URL prefix: /account/google/ads/keyword-opportunities
"""
from __future__ import annotations
import json
from datetime import datetime
from flask import Blueprint, render_template, jsonify, request, current_app
from sqlalchemy import text

from app import db
from app.auth.utils import login_required, current_account_id

keyword_promotion_bp = Blueprint(
    "keyword_promotion_bp",
    __name__,
    url_prefix="/account/google/ads/keyword-opportunities",
)


# ---------------------------------------------------------------------------
# Analysis helpers
# ---------------------------------------------------------------------------

def get_promotable_terms(aid: int) -> list[dict]:
    """Return search terms with conversions that aren't yet promoted to keywords."""
    try:
        rows = db.session.execute(
            text("""
                SELECT st.id,
                       st.search_term,
                       st.campaign_id,
                       ac.name  AS campaign_name,
                       st.clicks,
                       st.impressions,
                       st.cost_micros,
                       st.conversions
                FROM search_terms st
                JOIN ads_campaigns ac ON ac.id = st.campaign_id
                WHERE ac.account_id = :aid
                  AND st.added_as_keyword  = 0
                  AND st.added_as_negative = 0
                  AND st.conversions       >= 1
                  AND st.cost_micros       >= 5000000
                ORDER BY st.conversions DESC, st.cost_micros DESC
                LIMIT 50
            """),
            {"aid": aid},
        ).mappings().all()
    except Exception:
        current_app.logger.exception("get_promotable_terms failed")
        return []

    results = []
    for r in rows:
        cost = (r["cost_micros"] or 0) / 1_000_000
        conv = float(r["conversions"] or 0)
        impr = int(r["impressions"] or 0)
        clks = int(r["clicks"] or 0)
        results.append({
            "id": r["id"],
            "search_term": r["search_term"],
            "campaign_id": r["campaign_id"],
            "campaign_name": r["campaign_name"],
            "clicks": clks,
            "impressions": impr,
            "cost": round(cost, 2),
            "conversions": conv,
            "cpa": round(cost / conv, 2) if conv > 0 else None,
            "ctr": round(clks / impr * 100, 1) if impr > 0 else 0.0,
            "estimated_cpa_improvement": "Exact match typically reduces CPA 10–20% by cutting irrelevant traffic",
        })
    return results


def get_negative_recommendations(aid: int) -> list[dict]:
    """Return search terms spending budget with zero conversions."""
    try:
        rows = db.session.execute(
            text("""
                SELECT st.id,
                       st.search_term,
                       st.campaign_id,
                       ac.name  AS campaign_name,
                       st.clicks,
                       st.cost_micros
                FROM search_terms st
                JOIN ads_campaigns ac ON ac.id = st.campaign_id
                WHERE ac.account_id      = :aid
                  AND st.added_as_negative = 0
                  AND st.conversions       = 0
                  AND st.cost_micros       >= 5000000
                ORDER BY st.cost_micros DESC
                LIMIT 25
            """),
            {"aid": aid},
        ).mappings().all()
    except Exception:
        current_app.logger.exception("get_negative_recommendations failed")
        return []

    return [
        {
            "id": r["id"],
            "search_term": r["search_term"],
            "campaign_id": r["campaign_id"],
            "campaign_name": r["campaign_name"],
            "clicks": int(r["clicks"] or 0),
            "cost": round((r["cost_micros"] or 0) / 1_000_000, 2),
        }
        for r in rows
    ]


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@keyword_promotion_bp.get("/", endpoint="keyword_opportunities")
@login_required
def keyword_opportunities():
    aid = current_account_id()
    return render_template(
        "google/keyword_opportunities.html",
        promotable=get_promotable_terms(aid),
        negatives=get_negative_recommendations(aid),
    )


@keyword_promotion_bp.get("/data.json", endpoint="keyword_opportunities_data")
@login_required
def keyword_opportunities_data():
    aid = current_account_id()
    return jsonify(
        promotable=get_promotable_terms(aid),
        negatives=get_negative_recommendations(aid),
    )


@keyword_promotion_bp.post("/promote", endpoint="promote_term")
@login_required
def promote_term():
    aid = current_account_id()
    payload = request.get_json(force=True, silent=True) or {}
    st_id = payload.get("search_term_id")
    match_type = (payload.get("match_type") or "EXACT").upper()
    if match_type not in ("EXACT", "PHRASE"):
        match_type = "EXACT"

    if not st_id:
        return jsonify(ok=False, error="Missing search_term_id"), 400

    try:
        # Verify the search term belongs to this account
        row = db.session.execute(
            text("""
                SELECT st.id, st.search_term, st.cost_micros, st.conversions, st.campaign_id
                FROM search_terms st
                JOIN ads_campaigns ac ON ac.id = st.campaign_id
                WHERE st.id = :st_id AND ac.account_id = :aid
                LIMIT 1
            """),
            {"st_id": st_id, "aid": aid},
        ).mappings().first()

        if not row:
            return jsonify(ok=False, error="Search term not found"), 404

        term = row["search_term"]
        cost = (row["cost_micros"] or 0) / 1_000_000
        conv = float(row["conversions"] or 0)

        action_payload = json.dumps({
            "search_term": term,
            "match_type": match_type,
            "campaign_id": row["campaign_id"],
            "ad_group_id": None,
        })

        result = db.session.execute(
            text("""
                INSERT INTO ai_actions
                    (account_id, action_type, status, title, description, payload, created_at)
                VALUES
                    (:aid, 'promote_to_keyword', 'pending',
                     :title, :desc, :payload, NOW())
            """),
            {
                "aid": aid,
                "title": f'Add "{term}" as {match_type.lower()} match keyword',
                "desc": (
                    f'This search term spent ${cost:.2f} and generated {conv:.0f} '
                    f'conversion(s) — promote it to {match_type.lower()} match to '
                    f'capture more of this high-intent traffic.'
                ),
                "payload": action_payload,
            },
        )
        action_id = result.lastrowid

        # Mark as promoted so it doesn't re-appear
        db.session.execute(
            text("UPDATE search_terms SET added_as_keyword = 1 WHERE id = :id"),
            {"id": st_id},
        )
        db.session.commit()

        return jsonify(ok=True, action_id=action_id)

    except Exception:
        db.session.rollback()
        current_app.logger.exception("promote_term failed st_id=%s", st_id)
        return jsonify(ok=False, error="Something went wrong. Try again."), 500


@keyword_promotion_bp.post("/add-negative", endpoint="add_negative_from_opportunities")
@login_required
def add_negative_from_opportunities():
    aid = current_account_id()
    payload = request.get_json(force=True, silent=True) or {}
    st_id = payload.get("search_term_id")

    if not st_id:
        return jsonify(ok=False, error="Missing search_term_id"), 400

    try:
        row = db.session.execute(
            text("""
                SELECT st.id, st.search_term, st.campaign_id
                FROM search_terms st
                JOIN ads_campaigns ac ON ac.id = st.campaign_id
                WHERE st.id = :st_id AND ac.account_id = :aid
                LIMIT 1
            """),
            {"st_id": st_id, "aid": aid},
        ).mappings().first()

        if not row:
            return jsonify(ok=False, error="Search term not found"), 404

        # Insert into negative_keywords (upsert-style: ignore duplicate)
        db.session.execute(
            text("""
                INSERT IGNORE INTO negative_keywords
                    (account_id, campaign_id, keyword_text, match_type, created_at)
                VALUES (:aid, :cid, :kw, 'PHRASE', NOW())
            """),
            {"aid": aid, "cid": row["campaign_id"], "kw": row["search_term"]},
        )

        db.session.execute(
            text("UPDATE search_terms SET added_as_negative = 1 WHERE id = :id"),
            {"id": st_id},
        )
        db.session.commit()

        return jsonify(ok=True)

    except Exception:
        db.session.rollback()
        current_app.logger.exception("add_negative_from_opportunities failed st_id=%s", st_id)
        return jsonify(ok=False, error="Something went wrong. Try again."), 500
