"""
Issue tracker — persistent, self-evolving alert store for the Command Center.

Any tool or AI agent calls upsert_issue() when it finds a problem.
The command center reads get_active_issues() — no hardcoded list needed.
Issues auto-resolve if not refreshed in stale_days (default 7).
"""
from __future__ import annotations

import hashlib
import json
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
            CREATE TABLE IF NOT EXISTS cc_issues (
                id            INT AUTO_INCREMENT PRIMARY KEY,
                account_id    INT NOT NULL,
                source        VARCHAR(64) NOT NULL,
                issue_type    VARCHAR(128) NOT NULL,
                level         ENUM('critical','warning','info') NOT NULL DEFAULT 'warning',
                title         VARCHAR(255) NOT NULL,
                body          TEXT NOT NULL,
                cta_label     VARCHAR(100),
                cta_url       VARCHAR(500),
                metadata      JSON,
                fingerprint   VARCHAR(64) NOT NULL,
                discovered_at DATETIME NOT NULL,
                last_seen_at  DATETIME NOT NULL,
                resolved_at   DATETIME DEFAULT NULL,
                INDEX  idx_account_active (account_id, resolved_at),
                UNIQUE KEY uq_fp (account_id, fingerprint)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """))
        db.session.commit()
        _TABLE_CHECKED = True
    except Exception as exc:
        current_app.logger.debug("cc_issues table check: %s", exc)


def _fp(source: str, issue_type: str) -> str:
    return hashlib.sha256(f"{source}:{issue_type}".encode()).hexdigest()[:32]


def upsert_issue(
    account_id: int,
    *,
    source: str,
    issue_type: str,
    level: str,
    title: str,
    body: str,
    cta_label: Optional[str] = None,
    cta_url: Optional[str] = None,
    metadata: Optional[dict] = None,
) -> None:
    """Insert or update an issue. Same source+issue_type = same DB row (upsert).
    Call this whenever analysis finds a problem. Calling it again refreshes
    last_seen_at and clears resolved_at so the issue reappears if it was dismissed.
    """
    _ensure_table()
    fp = _fp(source, issue_type)
    now = datetime.datetime.utcnow()
    meta_json = json.dumps(metadata) if metadata else None
    try:
        db.session.execute(text("""
            INSERT INTO cc_issues
                (account_id, source, issue_type, level, title, body,
                 cta_label, cta_url, metadata, fingerprint,
                 discovered_at, last_seen_at, resolved_at)
            VALUES
                (:aid, :src, :itype, :lvl, :title, :body,
                 :cta_l, :cta_u, :meta, :fp,
                 :now, :now, NULL)
            ON DUPLICATE KEY UPDATE
                level        = VALUES(level),
                title        = VALUES(title),
                body         = VALUES(body),
                cta_label    = VALUES(cta_label),
                cta_url      = VALUES(cta_url),
                metadata     = VALUES(metadata),
                last_seen_at = VALUES(last_seen_at),
                resolved_at  = NULL
        """), {
            "aid": account_id, "src": source, "itype": issue_type,
            "lvl": level, "title": title, "body": body,
            "cta_l": cta_label, "cta_u": cta_url, "meta": meta_json,
            "fp": fp, "now": now,
        })
        db.session.commit()
    except Exception as exc:
        current_app.logger.debug("upsert_issue error: %s", exc)
        db.session.rollback()


def resolve_issue(account_id: int, *, source: str, issue_type: str) -> None:
    """Mark a specific issue resolved (e.g. when the condition clears)."""
    _ensure_table()
    fp = _fp(source, issue_type)
    try:
        db.session.execute(text("""
            UPDATE cc_issues SET resolved_at = NOW()
            WHERE account_id = :aid AND fingerprint = :fp AND resolved_at IS NULL
        """), {"aid": account_id, "fp": fp})
        db.session.commit()
    except Exception as exc:
        current_app.logger.debug("resolve_issue error: %s", exc)
        db.session.rollback()


def dismiss_issue(account_id: int, fingerprint: str) -> None:
    """User manually dismisses an issue from the dashboard."""
    _ensure_table()
    try:
        db.session.execute(text("""
            UPDATE cc_issues SET resolved_at = NOW()
            WHERE account_id = :aid AND fingerprint = :fp
        """), {"aid": account_id, "fp": fingerprint})
        db.session.commit()
    except Exception as exc:
        current_app.logger.debug("dismiss_issue error: %s", exc)
        db.session.rollback()


def get_active_issues(account_id: int) -> list[dict]:
    """Return all active (unresolved) issues for this account, priority-sorted."""
    _ensure_table()
    try:
        rows = db.session.execute(text("""
            SELECT fingerprint, source, issue_type, level, title, body, cta_label, cta_url,
                   metadata, discovered_at, last_seen_at
            FROM cc_issues
            WHERE account_id = :aid AND resolved_at IS NULL
            ORDER BY
                FIELD(level, 'critical', 'warning', 'info'),
                last_seen_at DESC
        """), {"aid": account_id}).fetchall()
        return [
            {
                "fingerprint":   r[0],
                "source":        r[1],
                "issue_type":    r[2],
                "level":         r[3],
                "icon":          _source_icon(r[1]),
                "title":         r[4],
                "text":          r[5],
                "cta":           r[6],
                "url":           r[7],
                "metadata":      json.loads(r[8]) if r[8] else None,
                "discovered_at": r[9],
                "last_seen_at":  r[10],
            }
            for r in rows
        ]
    except Exception as exc:
        current_app.logger.debug("get_active_issues error: %s", exc)
        return []


def auto_prune(account_id: int, stale_days: int = 7) -> None:
    """Auto-resolve issues whose analysis hasn't refreshed them in stale_days."""
    _ensure_table()
    try:
        db.session.execute(text("""
            UPDATE cc_issues SET resolved_at = NOW()
            WHERE account_id = :aid
              AND resolved_at IS NULL
              AND last_seen_at < DATE_SUB(NOW(), INTERVAL :days DAY)
        """), {"aid": account_id, "days": stale_days})
        db.session.commit()
    except Exception as exc:
        current_app.logger.debug("auto_prune error: %s", exc)
        db.session.rollback()


def _source_icon(source: str) -> str:
    return {
        "pacing":        "fa-gauge-high",
        "ngrams":        "fa-filter",
        "quality_score": "fa-star-half-stroke",
        "budget":        "fa-fire",
        "google_check":  "fa-shield-halved",
        "landing_pages": "fa-file-code",
        "gmb":           "fa-store",
        "lsa":           "fa-gavel",
        "facebook":      "fa-facebook",
        "seo":           "fa-magnifying-glass",
        "ai_analysis":   "fa-robot",
        "questionnaire": "fa-circle-question",
        "roas":          "fa-chart-line",
        "audiences":     "fa-users",
        "keywords":      "fa-key",
    }.get(source, "fa-triangle-exclamation")
