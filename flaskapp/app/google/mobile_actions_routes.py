import json
from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required
from sqlalchemy import text
from app import db
from app.auth.utils import current_account_id

mobile_actions_bp = Blueprint("mobile_actions_bp", __name__, url_prefix="/account/google/ads/review")


def _get_pending(aid: int) -> list[dict]:
    rows = db.session.execute(
        text("""
            SELECT id, action_type, title, description,
                   potential_savings, created_at, payload
            FROM ai_actions
            WHERE account_id = :aid AND status = 'pending'
            ORDER BY potential_savings DESC, created_at DESC
        """),
        {"aid": aid},
    ).mappings().all()
    return [dict(r) for r in rows]


def _approve(action_id: int, aid: int) -> None:
    db.session.execute(
        text("UPDATE ai_actions SET status='approved' WHERE id=:id AND account_id=:aid"),
        {"id": action_id, "aid": aid},
    )
    db.session.commit()


def _dismiss(action_id: int, aid: int) -> None:
    db.session.execute(
        text("UPDATE ai_actions SET status='dismissed' WHERE id=:id AND account_id=:aid"),
        {"id": action_id, "aid": aid},
    )
    db.session.commit()


@mobile_actions_bp.get("/", endpoint="review_index")
@login_required
def review_index():
    aid = current_account_id()
    actions = _get_pending(aid)
    actions_json = json.dumps([
        {
            "id": a["id"],
            "title": a["title"] or "Untitled action",
            "description": a["description"] or "",
            "action_type": a["action_type"] or "general",
            "potential_savings": float(a["potential_savings"] or 0),
            "created_at": str(a["created_at"]),
        }
        for a in actions
    ])
    return render_template(
        "google/mobile_actions.html",
        actions=actions,
        actions_json=actions_json,
        pending_count=len(actions),
    )


@mobile_actions_bp.post("/approve/<int:action_id>", endpoint="review_approve")
@login_required
def review_approve(action_id: int):
    aid = current_account_id()
    _approve(action_id, aid)
    remaining = len(_get_pending(aid))
    return jsonify(ok=True, remaining=remaining)


@mobile_actions_bp.post("/dismiss/<int:action_id>", endpoint="review_dismiss")
@login_required
def review_dismiss(action_id: int):
    aid = current_account_id()
    _dismiss(action_id, aid)
    remaining = len(_get_pending(aid))
    return jsonify(ok=True, remaining=remaining)


@mobile_actions_bp.get("/count.json", endpoint="review_count")
@login_required
def review_count():
    aid = current_account_id()
    return jsonify(pending=len(_get_pending(aid)))
