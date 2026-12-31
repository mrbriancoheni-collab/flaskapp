# app/google/negative_audit_routes.py
"""
Negative keyword audit — surfaces negatives that may be suppressing good leads.

URL prefix: /account/google/ads/negative-audit
"""
from __future__ import annotations

import logging

from flask import Blueprint, flash, jsonify, redirect, render_template, request, url_for
from flask_login import login_required

from app.auth.utils import current_account_id

log = logging.getLogger(__name__)

negative_audit_bp = Blueprint(
    "negative_audit_bp", __name__,
    url_prefix="/account/google/ads/negative-audit",
)


def _svc():
    from app.services import negative_audit_service
    return negative_audit_service


@negative_audit_bp.route("/")
@login_required
def audit_index():
    aid = current_account_id()
    try:
        flagged = _svc().get_flagged(aid)
    except Exception as exc:
        log.debug("audit_index error: %s", exc)
        flagged = []
    return render_template(
        "google/negative_audit.html",
        flagged=flagged,
        gads_active="negative_audit",
    )


@negative_audit_bp.route("/run", methods=["POST"])
@login_required
def run_audit():
    aid = current_account_id()
    try:
        result = _svc().run_audit(aid)
        return jsonify(ok=True, flagged=result["flagged"], total_checked=result["total_checked"])
    except Exception as exc:
        log.debug("run_audit error: %s", exc)
        return jsonify(ok=False, error=str(exc)), 500


@negative_audit_bp.route("/action")
def audit_action():
    """Email link handler: ?act=keep|remove&fp=FINGERPRINT&aid=ACCOUNT_ID"""
    act = request.args.get("act", "")
    fp = request.args.get("fp", "")
    aid = request.args.get("aid", type=int)

    if not fp or not aid or act not in ("keep", "remove"):
        flash("Invalid action link.", "error")
        return redirect(url_for("negative_audit_bp.audit_index"))

    try:
        if act == "keep":
            _svc().mark_kept(aid, fp)
            flash("Keyword kept — we won't flag it again.", "success")
        else:
            _svc().mark_removed(aid, fp)
            flash("Keyword marked for removal — remember to remove it in Google Ads.", "success")
    except Exception as exc:
        log.debug("audit_action error: %s", exc)
        flash("Action failed. Please try again.", "error")

    return redirect(url_for("negative_audit_bp.audit_index"))


@negative_audit_bp.route("/dismiss", methods=["POST"])
@login_required
def dismiss_keyword():
    """Keep a keyword from the UI (JSON body {fingerprint: ...})."""
    aid = current_account_id()
    data = request.get_json(silent=True) or {}
    fp = data.get("fingerprint", "")
    if not fp:
        return jsonify(ok=False, error="Missing fingerprint"), 400
    try:
        _svc().mark_kept(aid, fp)
        return jsonify(ok=True)
    except Exception as exc:
        log.debug("dismiss_keyword error: %s", exc)
        return jsonify(ok=False, error=str(exc)), 500


@negative_audit_bp.route("/send-email", methods=["POST"])
@login_required
def send_email():
    """Trigger audit email for the current account."""
    aid = current_account_id()
    try:
        sent = _svc().send_audit_email(aid)
        if sent:
            return jsonify(ok=True, message="Audit email sent.")
        return jsonify(ok=False, error="No flagged keywords to email, or email not configured."), 400
    except Exception as exc:
        log.debug("send_email error: %s", exc)
        return jsonify(ok=False, error=str(exc)), 500
