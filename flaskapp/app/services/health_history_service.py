"""
Health history service — weekly snapshots of each tool's health status.
Enables trend arrows (improving/stable/declining) on the Command Center.
"""
from __future__ import annotations

import datetime

from sqlalchemy import text
from flask import current_app

from app.extensions import db

_TABLE_CHECKED = False
TOOLS = ("gads", "facebook", "lsa", "gmb", "seo")
STATUSES = {"healthy": 3, "attention": 2, "critical": 1, "not_connected": 0}


def _ensure_table() -> None:
    global _TABLE_CHECKED
    if _TABLE_CHECKED:
        return
    try:
        db.session.execute(text("""
            CREATE TABLE IF NOT EXISTS tool_health_history (
                id            INT AUTO_INCREMENT PRIMARY KEY,
                account_id    INT NOT NULL,
                tool          VARCHAR(32) NOT NULL,
                health_status VARCHAR(16) NOT NULL,
                snapshot_date DATE NOT NULL,
                UNIQUE KEY uq_snapshot (account_id, tool, snapshot_date)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """))
        db.session.commit()
        _TABLE_CHECKED = True
    except Exception as exc:
        current_app.logger.debug("tool_health_history table check: %s", exc)
        _TABLE_CHECKED = True


def record_snapshot(account_id: int, tool_statuses: dict) -> None:
    """
    Write today's health snapshot for all tools.
    tool_statuses: {"gads": "healthy", "gmb": "critical", ...}
    Only writes each tool once per day (IGNORE on duplicate).
    """
    _ensure_table()
    today = datetime.date.today()
    for tool, status in tool_statuses.items():
        if status not in STATUSES:
            continue
        try:
            db.session.execute(text("""
                INSERT IGNORE INTO tool_health_history
                    (account_id, tool, health_status, snapshot_date)
                VALUES
                    (:aid, :tool, :status, :date)
            """), {"aid": account_id, "tool": tool, "status": status, "date": today})
        except Exception as exc:
            current_app.logger.debug("record_snapshot %s: %s", tool, exc)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()


def get_trends(account_id: int) -> dict:
    """
    Returns trend for each tool over last 4 weekly snapshots.
    Result: {"gads": "improving", "gmb": "declining", "lsa": "stable", ...}
    Possible values: "improving", "declining", "stable", "new", "unknown"
    """
    _ensure_table()
    since = datetime.date.today() - datetime.timedelta(days=28)
    trends = {}
    try:
        rows = db.session.execute(text("""
            SELECT tool, health_status, snapshot_date
            FROM tool_health_history
            WHERE account_id = :aid AND snapshot_date >= :since
            ORDER BY tool, snapshot_date ASC
        """), {"aid": account_id, "since": since}).fetchall()

        # Group by tool
        by_tool: dict[str, list[int]] = {}
        for row in rows:
            tool   = row[0]
            status = row[1]
            score  = STATUSES.get(status, 0)
            by_tool.setdefault(tool, []).append(score)

        for tool, scores in by_tool.items():
            if len(scores) < 2:
                trends[tool] = "new"
                continue
            first_half = scores[:len(scores) // 2]
            second_half = scores[len(scores) // 2:]
            avg_first  = sum(first_half)  / len(first_half)
            avg_second = sum(second_half) / len(second_half)
            diff = avg_second - avg_first
            if diff >= 0.5:
                trends[tool] = "improving"
            elif diff <= -0.5:
                trends[tool] = "declining"
            else:
                trends[tool] = "stable"
    except Exception as exc:
        current_app.logger.debug("get_trends error: %s", exc)

    # Fill missing tools
    for tool in TOOLS:
        trends.setdefault(tool, "unknown")
    return trends


def get_history(account_id: int, tool: str, days: int = 28) -> list[dict]:
    """Return raw snapshot history for a tool (for a sparkline or detail view)."""
    _ensure_table()
    since = datetime.date.today() - datetime.timedelta(days=days)
    try:
        rows = db.session.execute(text("""
            SELECT snapshot_date, health_status
            FROM tool_health_history
            WHERE account_id = :aid AND tool = :tool AND snapshot_date >= :since
            ORDER BY snapshot_date ASC
        """), {"aid": account_id, "tool": tool, "since": since}).fetchall()
        return [{"date": str(r[0]), "status": r[1], "score": STATUSES.get(r[1], 0)} for r in rows]
    except Exception:
        return []
