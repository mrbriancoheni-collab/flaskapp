# app/google/ngram_routes.py
"""
N-gram pattern mining for Google Ads search terms.

Finds recurring word patterns across all search terms, classifies them
(suggest negative / review / keep), and lets users block an entire theme
in one click.

URL prefix: /account/google/ads/ngrams
"""
from __future__ import annotations

import re
from collections import defaultdict
from typing import Any

from flask import Blueprint, current_app, jsonify, render_template, request
from sqlalchemy import text

from app import db
from app.auth.utils import current_account_id, login_required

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

# These bigrams are always kept even though parts are stop words
ALWAYS_KEEP_BIGRAMS = {"near me", "how to"}

# Patterns that signal a likely negative theme
NEGATIVE_SIGNALS = {
    "diy", "free", "cheap", "job", "career", "salary", "hire", "review",
    "reviews", "how to", "yourself", "repair yourself", "school", "class",
    "training", "certification", "license", "permit", "forum", "reddit",
    "youtube", "video", "tutorial", "diagram", "picture", "image",
    "wholesale", "wholesale price", "bulk", "cheap", "discount", "coupon",
    "code", "refund", "complaint", "complain", "scam", "fake",
}


def _tokenize(text_: str) -> list[str]:
    """Lowercase and split into words, stripping punctuation."""
    return re.findall(r"[a-z0-9]+", text_.lower())


def mine_search_term_ngrams(aid: int) -> list[dict]:
    """
    Mine unigrams and bigrams from all non-negated search terms for the account.
    Returns list of dicts sorted by total_cost desc.
    """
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
        return []

    if not rows:
        return []

    # Aggregate cost across all terms to compute account-level avg CPC
    total_account_cost = sum(r["cost_micros"] or 0 for r in rows) / 1_000_000
    total_account_clicks = sum(r["clicks"] or 0 for r in rows)
    account_avg_cpc = (total_account_cost / total_account_clicks) if total_account_clicks else 0.0

    # --- Build ngram → list of matching row indices ---
    ngram_rows: dict[str, list[int]] = defaultdict(list)

    for idx, row in enumerate(rows):
        words = _tokenize(row["search_term"])
        seen_in_term: set[str] = set()

        # Unigrams
        for w in words:
            if w not in STOP_WORDS or w in {"free", "cheap"}:
                if w not in seen_in_term:
                    ngram_rows[w].append(idx)
                    seen_in_term.add(w)

        # Bigrams
        for i in range(len(words) - 1):
            bg = f"{words[i]} {words[i + 1]}"
            # Keep if either word is non-stop, or it's in the always-keep list
            if bg in ALWAYS_KEEP_BIGRAMS or not (
                words[i] in STOP_WORDS and words[i + 1] in STOP_WORDS
            ):
                if bg not in seen_in_term:
                    ngram_rows[bg].append(idx)
                    seen_in_term.add(bg)

    # --- Aggregate stats per ngram ---
    results: list[dict] = []

    for ngram, indices in ngram_rows.items():
        if len(indices) < 2:
            continue  # only appears in one term — not a pattern

        matched = [rows[i] for i in indices]
        total_cost = sum((r["cost_micros"] or 0) for r in matched) / 1_000_000
        total_conv = sum(float(r["conversions"] or 0) for r in matched)
        cost_per_conv = round(total_cost / total_conv, 2) if total_conv > 0 else None
        total_clicks = sum(r["clicks"] or 0 for r in matched)
        ngram_avg_cpc = (total_cost / total_clicks) if total_clicks else 0.0
        cpc_vs_avg = round((ngram_avg_cpc / account_avg_cpc - 1) * 100, 1) if account_avg_cpc else 0.0

        # Example terms (up to 3)
        example_terms = [r["search_term"] for r in matched[:3]]

        # Classify
        is_negative = any(sig in ngram for sig in NEGATIVE_SIGNALS)
        if is_negative:
            suggested_action = "negative"
        elif total_conv > 0:
            suggested_action = "keep"
        else:
            suggested_action = "review"

        results.append(
            {
                "ngram": ngram,
                "is_bigram": " " in ngram,
                "count": len(indices),
                "total_cost": round(total_cost, 2),
                "total_conversions": round(total_conv, 1),
                "cost_per_conv": cost_per_conv,
                "cpc_vs_account_avg": cpc_vs_avg,
                "example_terms": example_terms,
                "suggested_action": suggested_action,
            }
        )

    results.sort(key=lambda x: x["total_cost"], reverse=True)
    return results


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------


@ngram_bp.get("/", endpoint="ngrams_index")
@login_required
def ngrams_index():
    aid = current_account_id()
    analysis = mine_search_term_ngrams(aid)
    return render_template("google/ngrams.html", analysis=analysis)


@ngram_bp.get("/data.json", endpoint="ngrams_data")
@login_required
def ngrams_data():
    aid = current_account_id()
    return jsonify(mine_search_term_ngrams(aid))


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
        # Find matching search terms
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
            # Insert into negative_keywords
            db.session.execute(
                text("""
                    INSERT INTO negative_keywords
                        (account_id, campaign_id, keyword_text, match_type, created_at)
                    VALUES (:aid, :cid, :kw, :mt, NOW())
                    ON DUPLICATE KEY UPDATE match_type = VALUES(match_type)
                """),
                {
                    "aid": aid,
                    "cid": campaign_id or 0,
                    "kw": row["search_term"],
                    "mt": match_type,
                },
            )
            # Mark as negated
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
