# app/google/ngram_routes.py
"""
N-gram pattern mining for Google Ads search terms.

Finds recurring word patterns across all search terms, classifies them
(suggest negative / review / keep), and lets users block an entire theme
in one click. Context-aware: won't flag "free estimate" if the business
offers free estimates, respects per-account allow-lists.

URL prefix: /account/google/ads/ngrams
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from typing import Any

from flask import Blueprint, current_app, jsonify, render_template, request
from sqlalchemy import text

from app import db
from app.auth.utils import current_account_id, login_required
from app.services.issue_tracker import upsert_issue, resolve_issue

ngram_bp = Blueprint("ngram_bp", __name__, url_prefix="/account/google/ads/ngrams")

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

STOP_WORDS = {
    "the", "a", "an", "in", "of", "to", "and", "or", "for", "with",
    "my", "your", "near", "me", "best", "how", "do", "i", "can", "what",
    "is", "are", "was", "be", "it", "this", "that", "at", "by", "on",
    "up", "us", "we", "get", "our", "their", "his", "her", "its", "if",
    "not", "no", "so", "as", "about", "just", "from", "into",
}

ALWAYS_KEEP_BIGRAMS = {"near me", "how to"}

# Words that signal non-buyer intent
NON_BUYER_SIGNALS = {
    "job", "career", "salary", "hire", "school", "class", "training",
    "certification", "forum", "reddit", "youtube", "video", "tutorial",
    "diagram", "picture", "image", "wholesale", "bulk", "coupon",
    "refund", "complaint", "complain", "scam", "fake", "yourself",
}

# Bigrams that are always suspicious non-buyer intent
NON_BUYER_BIGRAMS = {"how to", "repair yourself", "hire me"}

# Budget terms: bad for premium, possibly OK for budget businesses
BUDGET_TERMS = {"cheap", "affordable", "budget", "discount"}

# DIY terms
DIY_TERMS = {"diy"}

# Free-service terms: context-dependent
FREE_ESTIMATE_BIGRAMS = {"free estimate", "free quote", "free inspection", "free consultation", "free assessment"}


def _tokenize(text_: str) -> list[str]:
    """Lowercase and split into words, stripping punctuation."""
    return re.findall(r"[a-z0-9]+", text_.lower())


# ---------------------------------------------------------------------------
# DB helpers
# ---------------------------------------------------------------------------

def _ensure_allowlist_table() -> None:
    """Create ngram_allowlist table if it doesn't exist."""
    try:
        db.session.execute(text("""
            CREATE TABLE IF NOT EXISTS ngram_allowlist (
                id INT AUTO_INCREMENT PRIMARY KEY,
                account_id INT NOT NULL,
                ngram VARCHAR(100) NOT NULL,
                reason VARCHAR(255),
                created_at DATETIME DEFAULT NOW(),
                UNIQUE KEY unique_ngram_per_account (account_id, ngram)
            )
        """))
        db.session.commit()
    except Exception:
        db.session.rollback()


def _get_allowlist(aid: int) -> set[str]:
    """Return set of allow-listed ngrams for this account."""
    try:
        _ensure_allowlist_table()
        rows = db.session.execute(
            text("SELECT ngram FROM ngram_allowlist WHERE account_id = :aid"),
            {"aid": aid},
        ).mappings().all()
        return {r["ngram"].lower() for r in rows}
    except Exception:
        return set()


def _get_allowlist_with_reasons(aid: int) -> list[dict]:
    """Return full allow-list records for display."""
    try:
        _ensure_allowlist_table()
        rows = db.session.execute(
            text("SELECT ngram, reason, created_at FROM ngram_allowlist WHERE account_id = :aid ORDER BY created_at DESC"),
            {"aid": aid},
        ).mappings().all()
        return [dict(r) for r in rows]
    except Exception:
        return []


def _get_account_context(aid: int) -> dict:
    """Get AccountProfile context for smart classification."""
    try:
        row = db.session.execute(
            text("""
                SELECT business_name, industry, business_type, unique_value_prop,
                       primary_services, avg_job_value
                FROM account_profile WHERE account_id = :aid LIMIT 1
            """),
            {"aid": aid},
        ).mappings().first()
        if not row:
            return {}
        ctx = dict(row)
        try:
            ctx["services_list"] = json.loads(ctx.get("primary_services") or "[]")
        except Exception:
            ctx["services_list"] = []
        return ctx
    except Exception:
        return {}


# ---------------------------------------------------------------------------
# Classification
# ---------------------------------------------------------------------------

def _offers_free_service(ctx: dict) -> bool:
    """Heuristic: does this business likely offer free estimates/quotes?"""
    check_fields = [
        ctx.get("unique_value_prop", ""),
        ctx.get("business_type", ""),
        " ".join(ctx.get("services_list", [])),
    ]
    combined = " ".join(str(f) for f in check_fields).lower()
    return any(kw in combined for kw in ("free estimate", "free quote", "free inspection", "free consultation", "no cost estimate"))


def _matches_service(ngram: str, ctx: dict) -> bool:
    """Check if ngram matches a service the business explicitly offers."""
    if not ctx:
        return False
    combined = " ".join([
        ctx.get("unique_value_prop", ""),
        " ".join(ctx.get("services_list", [])),
        ctx.get("business_type", ""),
    ]).lower()
    return ngram in combined


def _term_matches_campaign(search_term: str, campaign_name: str) -> bool:
    """True if the search term is semantically aligned with the campaign's purpose.
    Prevents flagging "free estimate" in a 'Free Estimate Campaign'.
    """
    skip = {
        "the", "a", "an", "in", "of", "to", "and", "or", "for", "with",
        "my", "your", "near", "me", "best", "campaign", "ads", "google",
        "search", "general", "branded", "brand", "broad",
    }
    campaign_words = set(campaign_name.lower().split()) - skip
    term_words = set(search_term.lower().split()) - skip
    return len(campaign_words & term_words) >= 2


def _smart_classify(ngram: str, ctx: dict, conversions: float) -> tuple[str, str]:
    """
    Returns (suggested_action, reason_note).
    Priority: conversions > service match > free-estimate context > DIY > budget > non-buyer > default review.
    """
    avg_job_value = float(ctx.get("avg_job_value") or 0)

    # 1. Has converted — always keep
    if conversions > 0:
        return "keep", "This term has converted — keep it."

    # 2. Matches a service the business explicitly offers
    if _matches_service(ngram, ctx):
        return "review", "This matches a service you offer — verify before blocking."

    # 3. Free estimate context-dependent logic
    if ngram in FREE_ESTIMATE_BIGRAMS or ngram == "free":
        if _offers_free_service(ctx):
            return "review", "If you offer free estimates, keep this term — it may be your audience."
        return "negative", "High 'free' intent — block if you charge for this service."

    # 4. DIY / repair yourself
    if any(d in ngram for d in DIY_TERMS) or "yourself" in ngram or ngram in NON_BUYER_BIGRAMS:
        return "negative", "DIY intent — these searchers want to do it themselves."

    # 5. Budget terms — price-sensitive based on avg job value
    if ngram in BUDGET_TERMS or any(b in ngram for b in BUDGET_TERMS):
        if avg_job_value > 500:
            return "negative", "Budget-focused terms rarely convert for premium-priced services."
        if 0 < avg_job_value <= 200:
            return "review", "Budget terms can work for lower-priced services — check your conversion data."
        return "review", "Budget-intent term — review whether these match your pricing."

    # 6. Non-buyer signals
    if any(sig in ngram for sig in NON_BUYER_SIGNALS):
        return "negative", "Non-buyer intent."

    # 7. Default
    return "review", "Review before blocking."


# ---------------------------------------------------------------------------
# Core analysis
# ---------------------------------------------------------------------------

def mine_search_term_ngrams(aid: int) -> dict:
    """
    Mine unigrams and bigrams from non-negated search terms for the account.
    Returns dict with 'patterns' list and 'allowlisted' list.
    """
    allowlist = _get_allowlist(aid)
    ctx = _get_account_context(aid)

    try:
        rows = db.session.execute(
            text("""
                SELECT st.id, st.search_term, st.cost_micros, st.conversions,
                       st.clicks, ac.name AS campaign_name
                FROM search_terms st
                JOIN ads_campaigns ac ON ac.id = st.campaign_id
                WHERE ac.account_id = :aid
                  AND st.added_as_negative = 0
                  AND st.search_term IS NOT NULL
            """),
            {"aid": aid},
        ).mappings().all()
    except Exception:
        current_app.logger.exception("ngram: failed to load search terms")
        return {"patterns": [], "allowlisted": _get_allowlist_with_reasons(aid)}

    if not rows:
        return {"patterns": [], "allowlisted": _get_allowlist_with_reasons(aid)}

    total_account_cost = sum(r["cost_micros"] or 0 for r in rows) / 1_000_000
    total_account_clicks = sum(r["clicks"] or 0 for r in rows)
    account_avg_cpc = (total_account_cost / total_account_clicks) if total_account_clicks else 0.0

    # Build ngram → list of matching row indices, skipping campaign-aligned terms
    ngram_rows: dict[str, list[int]] = defaultdict(list)
    # Track which terms per ngram came from aligned campaigns (don't count toward negative)
    ngram_campaign_aligned: dict[str, int] = defaultdict(int)

    for idx, row in enumerate(rows):
        words = _tokenize(row["search_term"])
        seen_in_term: set[str] = set()

        # Unigrams
        for w in words:
            if w not in STOP_WORDS or w in {"free", "cheap"}:
                if w not in seen_in_term:
                    ngram_rows[w].append(idx)
                    seen_in_term.add(w)
                    if _term_matches_campaign(row["search_term"], row["campaign_name"]):
                        ngram_campaign_aligned[w] += 1

        # Bigrams
        for i in range(len(words) - 1):
            bg = f"{words[i]} {words[i + 1]}"
            if bg in ALWAYS_KEEP_BIGRAMS or not (
                words[i] in STOP_WORDS and words[i + 1] in STOP_WORDS
            ):
                if bg not in seen_in_term:
                    ngram_rows[bg].append(idx)
                    seen_in_term.add(bg)
                    if _term_matches_campaign(row["search_term"], row["campaign_name"]):
                        ngram_campaign_aligned[bg] += 1

    results: list[dict] = []

    for ngram, indices in ngram_rows.items():
        if len(indices) < 2:
            continue

        matched = [rows[i] for i in indices]
        total_cost = sum((r["cost_micros"] or 0) for r in matched) / 1_000_000
        total_conv = sum(float(r["conversions"] or 0) for r in matched)
        cost_per_conv = round(total_cost / total_conv, 2) if total_conv > 0 else None
        total_clicks = sum(r["clicks"] or 0 for r in matched)
        ngram_avg_cpc = (total_cost / total_clicks) if total_clicks else 0.0
        cpc_vs_avg = round((ngram_avg_cpc / account_avg_cpc - 1) * 100, 1) if account_avg_cpc else 0.0
        example_terms = [r["search_term"] for r in matched[:3]]

        # Classify
        is_allowlisted = ngram in allowlist
        suggested_action, reason_note = _smart_classify(ngram, ctx, total_conv)

        # If majority of occurrences are campaign-aligned, downgrade negative → review
        aligned_count = ngram_campaign_aligned.get(ngram, 0)
        if suggested_action == "negative" and aligned_count > 0 and aligned_count >= len(indices) // 2:
            suggested_action = "review"
            reason_note = "Many occurrences match a campaign designed for this — review before blocking."

        results.append({
            "ngram": ngram,
            "is_bigram": " " in ngram,
            "count": len(indices),
            "total_cost": round(total_cost, 2),
            "total_conversions": round(total_conv, 1),
            "cost_per_conv": cost_per_conv,
            "cpc_vs_account_avg": cpc_vs_avg,
            "example_terms": example_terms,
            "suggested_action": suggested_action,
            "reason_note": reason_note,
            "is_allowlisted": is_allowlisted,
            "is_context_alert": (
                "service you offer" in reason_note or "free estimates" in reason_note
            ),
        })

    results.sort(key=lambda x: x["total_cost"], reverse=True)

    # Separate allowlisted from active patterns
    active = [r for r in results if not r["is_allowlisted"]]
    return {
        "patterns": active,
        "allowlisted": _get_allowlist_with_reasons(aid),
    }


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

def _track_ngram_issues(aid: int, patterns: list) -> None:
    """Write wasted-spend issues from n-gram analysis to the command center."""
    try:
        negative_patterns = [p for p in patterns if p.get("suggested_action") == "negative"]
        wasted_count = len(negative_patterns)
        wasted_spend = sum(p.get("total_cost", 0) for p in negative_patterns)
        if wasted_count > 0 and wasted_spend > 50:
            upsert_issue(
                aid, source="ngrams", issue_type="wasted_spend",
                level="warning",
                title=f"${wasted_spend:,.0f} spent on {wasted_count} non-converting search term pattern{'s' if wasted_count > 1 else ''}",
                body=(
                    f"{wasted_count} search term pattern{'s' if wasted_count > 1 else ''} cost "
                    f"${wasted_spend:,.0f} with zero conversions. "
                    "Adding them as negative keywords will stop this wasted spend immediately."
                ),
                cta_label="Block Wasters", cta_url="/account/google/ads/ngrams",
                metadata={"count": wasted_count, "spend": round(wasted_spend, 2)},
            )
        else:
            resolve_issue(aid, source="ngrams", issue_type="wasted_spend")
    except Exception:
        current_app.logger.debug("ngrams: issue tracking skipped")


@ngram_bp.get("/", endpoint="ngrams_index")
@login_required
def ngrams_index():
    aid = current_account_id()
    data = mine_search_term_ngrams(aid)
    _track_ngram_issues(aid, data["patterns"])
    return render_template("google/ngrams.html", analysis=data["patterns"], allowlisted=data["allowlisted"])


@ngram_bp.get("/data.json", endpoint="ngrams_data")
@login_required
def ngrams_data():
    aid = current_account_id()
    data = mine_search_term_ngrams(aid)
    _track_ngram_issues(aid, data["patterns"])
    return jsonify(data)


@ngram_bp.post("/add-negative-theme", endpoint="ngrams_add_negative")
@login_required
def ngrams_add_negative():
    """Block every search term containing a given ngram."""
    aid = current_account_id()
    payload = request.get_json(silent=True) or {}
    ngram: str = (payload.get("ngram") or "").strip().lower()
    match_type: str = (payload.get("match_type") or "PHRASE").upper()
    campaign_id: Any = payload.get("campaign_id") or None

    if not ngram:
        return jsonify({"ok": False, "error": "ngram required"}), 400
    if match_type not in ("PHRASE", "EXACT"):
        match_type = "PHRASE"

    added = 0
    try:
        rows = db.session.execute(
            text("""
                SELECT st.id, st.search_term
                FROM search_terms st
                JOIN ads_campaigns ac ON ac.id = st.campaign_id
                WHERE ac.account_id = :aid
                  AND st.added_as_negative = 0
                  AND LOWER(st.search_term) LIKE :pattern
            """),
            {"aid": aid, "pattern": f"%{ngram}%"},
        ).mappings().all()

        for row in rows:
            db.session.execute(
                text("""
                    INSERT INTO negative_keywords
                        (account_id, campaign_id, keyword_text, match_type, created_at)
                    VALUES (:aid, :cid, :kw, :mt, NOW())
                    ON DUPLICATE KEY UPDATE match_type = VALUES(match_type)
                """),
                {"aid": aid, "cid": campaign_id or 0, "kw": row["search_term"], "mt": match_type},
            )
            db.session.execute(
                text("UPDATE search_terms SET added_as_negative = 1 WHERE id = :id"),
                {"id": row["id"]},
            )
            added += 1

        db.session.commit()
    except Exception:
        db.session.rollback()
        current_app.logger.exception("ngrams_add_negative failed ngram=%s", ngram)
        return jsonify({"ok": False, "error": "Database error"}), 500

    return jsonify({"ok": True, "added": added, "ngram": ngram})


@ngram_bp.post("/allow-ngram", endpoint="ngrams_allow")
@login_required
def ngrams_allow():
    """Add an ngram to the allow-list (never suggest as negative)."""
    aid = current_account_id()
    payload = request.get_json(silent=True) or {}
    ngram: str = (payload.get("ngram") or "").strip().lower()
    reason: str = (payload.get("reason") or "").strip()[:255]

    if not ngram:
        return jsonify({"ok": False, "error": "ngram required"}), 400

    try:
        _ensure_allowlist_table()
        db.session.execute(
            text("""
                INSERT INTO ngram_allowlist (account_id, ngram, reason, created_at)
                VALUES (:aid, :ngram, :reason, NOW())
                ON DUPLICATE KEY UPDATE reason = VALUES(reason)
            """),
            {"aid": aid, "ngram": ngram, "reason": reason},
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        current_app.logger.exception("ngrams_allow failed ngram=%s", ngram)
        return jsonify({"ok": False, "error": "Database error"}), 500

    return jsonify({"ok": True, "ngram": ngram})


@ngram_bp.post("/remove-allow", endpoint="ngrams_remove_allow")
@login_required
def ngrams_remove_allow():
    """Remove an ngram from the allow-list."""
    aid = current_account_id()
    payload = request.get_json(silent=True) or {}
    ngram: str = (payload.get("ngram") or "").strip().lower()

    if not ngram:
        return jsonify({"ok": False, "error": "ngram required"}), 400

    try:
        _ensure_allowlist_table()
        db.session.execute(
            text("DELETE FROM ngram_allowlist WHERE account_id = :aid AND ngram = :ngram"),
            {"aid": aid, "ngram": ngram},
        )
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"ok": False, "error": "Database error"}), 500

    return jsonify({"ok": True, "ngram": ngram})


@ngram_bp.get("/allowlist.json", endpoint="ngrams_allowlist_json")
@login_required
def ngrams_allowlist_json():
    aid = current_account_id()
    return jsonify(_get_allowlist_with_reasons(aid))
