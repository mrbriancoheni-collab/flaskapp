# app/admin/email_webhooks.py
"""Brevo transactional email event webhook handler."""
from __future__ import annotations

import hmac
import hashlib
import logging
from datetime import datetime

from flask import Blueprint, request, jsonify, current_app

from app import db
from app.models_leads import LeadContact, LeadContactEmail, EmailUnsubscribe

logger = logging.getLogger(__name__)

email_webhooks_bp = Blueprint('email_webhooks', __name__, url_prefix='/api/webhooks')


@email_webhooks_bp.route('/brevo/email', methods=['POST'])
def brevo_email_event():
    """Receive Brevo transactional email events and update lead tracking."""
    secret = current_app.config.get('BREVO_WEBHOOK_SECRET', '')
    if secret:
        sig = request.headers.get('X-Brevo-Signature', '')
        expected = hmac.new(secret.encode(), request.data, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            logger.warning("Brevo webhook: invalid signature")
            return jsonify({'error': 'invalid signature'}), 401

    payload = request.get_json(silent=True) or {}
    events = payload if isinstance(payload, list) else [payload]

    for event in events:
        try:
            _handle_brevo_event(event)
        except Exception:
            logger.exception("Error handling Brevo event: %s", event.get('event'))

    return jsonify({'ok': True}), 200


def _handle_brevo_event(event: dict) -> None:
    event_type = event.get('event', '')
    to_email = (event.get('email') or '').lower().strip()
    message_id = event.get('message-id') or event.get('message_id') or ''
    now = datetime.utcnow()

    if not event_type or not to_email:
        return

    # Find the LeadContactEmail record
    lce: LeadContactEmail | None = None
    if message_id:
        lce = LeadContactEmail.query.filter_by(brevo_message_id=message_id).first()
    if lce is None:
        lce = (
            LeadContactEmail.query
            .filter(
                db.func.lower(LeadContactEmail.to_email) == to_email,
                LeadContactEmail.status.in_(['sent', 'delivered', 'opened', 'clicked'])
            )
            .order_by(LeadContactEmail.sent_at.desc())
            .first()
        )

    if event_type == 'opened':
        if lce and lce.status not in ('clicked', 'replied'):
            lce.status = 'opened'
            if not lce.opened_at:
                lce.opened_at = now
        lc = _get_lead_contact(lce, to_email)
        if lc and lc.email_status not in ('replied', 'bounced', 'unsubscribed'):
            lc.email_status = 'opened'
            if not lc.first_opened_at:
                lc.first_opened_at = now
        logger.info("Brevo: opened — %s", to_email)

    elif event_type == 'clicked':
        if lce:
            lce.status = 'clicked'
            if not lce.clicked_at:
                lce.clicked_at = now
        lc = _get_lead_contact(lce, to_email)
        if lc and lc.email_status not in ('replied', 'bounced', 'unsubscribed'):
            lc.email_status = 'opened'
        logger.info("Brevo: clicked — %s", to_email)

    elif event_type == 'replied':
        if lce:
            lce.status = 'clicked'  # closest available status in LeadContactEmail enum
        lc = _get_lead_contact(lce, to_email)
        if lc:
            lc.email_status = 'replied'
            lc.replied_at = now
        logger.info("Brevo: replied — %s (sequence stopped)", to_email)

    elif event_type in ('hard_bounce', 'spam'):
        if lce:
            lce.status = 'bounced'
            lce.bounced_at = now
        lc = _get_lead_contact(lce, to_email)
        if lc:
            lc.email_status = 'bounced'
        logger.info("Brevo: %s — %s", event_type, to_email)

    elif event_type in ('soft_bounce',):
        logger.info("Brevo: soft_bounce — %s (ignored)", to_email)

    elif event_type == 'unsubscribe':
        lc = _get_lead_contact(lce, to_email)
        if lc:
            lc.email_status = 'unsubscribed'
            lc.unsubscribed_at = now
        if to_email and not EmailUnsubscribe.query.filter(
            db.func.lower(EmailUnsubscribe.email) == to_email
        ).first():
            db.session.add(EmailUnsubscribe(email=to_email))
        logger.info("Brevo: unsubscribed — %s", to_email)

    else:
        logger.debug("Brevo: unhandled event '%s' for %s", event_type, to_email)
        return

    db.session.commit()


def _get_lead_contact(lce: LeadContactEmail | None, to_email: str) -> LeadContact | None:
    if lce and lce.contact_id:
        return LeadContact.query.get(lce.contact_id)
    if to_email:
        from sqlalchemy import text as sa_text
        row = db.session.execute(
            sa_text("""
                SELECT lc.id FROM lead_contacts lc
                INNER JOIN company_contacts cc ON lc.company_contact_id = cc.id
                WHERE LOWER(cc.email) = :email
                ORDER BY lc.last_email_sent_at DESC
                LIMIT 1
            """),
            {'email': to_email}
        ).fetchone()
        if row:
            return LeadContact.query.get(row[0])
    return None
