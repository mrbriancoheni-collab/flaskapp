"""
Learning service — records user approve/dismiss feedback on AI actions
and surfaces which action types are trusted vs unwanted per account.
"""
from __future__ import annotations

import datetime
from typing import Optional

from sqlalchemy import text
from flask import current_app

from app.extensions import db

_TABLE_CHECKED = False


def _ensure_table() -> None:
    global _TABLE_CHECKED
    if _TABLE_CHECKED:
        return
    try:
        db.session.execute(text("""
            CREATE TABLE IF NOT EXISTS ai_action_feedback (
                id              INT AUTO_INCREMENT PRIMARY KEY,
                account_id      INT NOT NULL,
                action_type     VARCHAR(128) NOT NULL,
                approved_count  INT NOT NULL DEFAULT 0,
                dismissed_count INT NOT NULL DEFAULT 0,
                last_feedback   DATETIME,
                suppress_until  DATETIME DEFAULT NULL,
                UNIQUE KEY uq_account_type (account_id, action_type)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """))
        db.session.commit()
        _TABLE_CHECKED = True
    except Exception as exc:
        current_app.logger.debug("ai_action_feedback table check: %s", exc)
        _TABLE_CHECKED = True


def record_feedback(account_id: int, action_type: str, outcome: str) -> None:
    """
    outcome: 'approved' or 'dismissed'
    Call this whenever a user approves or dismisses an AI action.
    """
    _ensure_table()
    if not action_type or outcome not in ("approved", "dismissed"):
        return
    col = "approved_count" if outcome == "approved" else "dismissed_count"
    now = datetime.datetime.utcnow()
    try:
        db.session.execute(text(f"""
            INSERT INTO ai_action_feedback
                (account_id, action_type, {col}, last_feedback)
            VALUES
                (:aid, :atype, 1, :now)
            ON DUPLICATE KEY UPDATE
                {col}      = {col} + 1,
                last_feedback = VALUES(last_feedback)
        """), {"aid": account_id, "atype": action_type, "now": now})

        # If dismiss rate >= 80% with >= 5 decisions → suppress for 30 days
        db.session.execute(text("""
            UPDATE ai_action_feedback
            SET suppress_until = DATE_ADD(NOW(), INTERVAL 30 DAY)
            WHERE account_id = :aid
              AND action_type = :atype
              AND (approved_count + dismissed_count) >= 5
              AND dismissed_count * 1.0 / (approved_count + dismissed_count) >= 0.80
              AND (suppress_until IS NULL OR suppress_until < NOW())
        """), {"aid": account_id, "atype": action_type})

        db.session.commit()
    except Exception as exc:
        current_app.logger.debug("record_feedback error: %s", exc)
        db.session.rollback()


def is_suppressed(account_id: int, action_type: str) -> bool:
    """True if this action type is currently suppressed for this account."""
    _ensure_table()
    try:
        row = db.session.execute(text("""
            SELECT suppress_until FROM ai_action_feedback
            WHERE account_id = :aid AND action_type = :atype
        """), {"aid": account_id, "atype": action_type}).fetchone()
        if not row or row[0] is None:
            return False
        return row[0] > datetime.datetime.utcnow()
    except Exception:
        return False


def get_confidence(account_id: int, action_type: str) -> Optional[float]:
    """
    Returns approval confidence 0.0–1.0, or None if not enough data.
    1.0 = always approved, 0.0 = always dismissed.
    """
    _ensure_table()
    try:
        row = db.session.execute(text("""
            SELECT approved_count, dismissed_count
            FROM ai_action_feedback
            WHERE account_id = :aid AND action_type = :atype
        """), {"aid": account_id, "atype": action_type}).fetchone()
        if not row:
            return None
        total = (row[0] or 0) + (row[1] or 0)
        if total < 3:
            return None
        return round((row[0] or 0) / total, 2)
    except Exception:
        return None


def get_suppressed_types(account_id: int) -> list[str]:
    """Return action_types currently suppressed for this account."""
    _ensure_table()
    try:
        rows = db.session.execute(text("""
            SELECT action_type FROM ai_action_feedback
            WHERE account_id = :aid
              AND suppress_until > NOW()
        """), {"aid": account_id}).fetchall()
        return [r[0] for r in rows]
    except Exception:
        return []


def get_all_feedback(account_id: int) -> list[dict]:
    """Return full feedback history for the account (for display/debugging)."""
    _ensure_table()
    try:
        rows = db.session.execute(text("""
            SELECT action_type, approved_count, dismissed_count,
                   last_feedback, suppress_until
            FROM ai_action_feedback
            WHERE account_id = :aid
            ORDER BY (approved_count + dismissed_count) DESC
        """), {"aid": account_id}).fetchall()
        result = []
        for r in rows:
            total = (r[1] or 0) + (r[2] or 0)
            conf  = round(r[1] / total, 2) if total >= 3 else None
            suppressed = bool(r[4] and r[4] > datetime.datetime.utcnow())
            result.append({
                "action_type":     r[0],
                "approved":        r[1] or 0,
                "dismissed":       r[2] or 0,
                "total":           total,
                "confidence":      conf,
                "suppressed":      suppressed,
                "suppress_until":  r[4],
                "last_feedback":   r[3],
            })
        return result
    except Exception:
        return []
