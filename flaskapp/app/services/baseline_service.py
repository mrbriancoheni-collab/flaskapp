"""
Baseline service — per-account performance baselines computed from 90-day history.
Alert thresholds self-calibrate: they fire when this week deviates from the
account's own norm, not a hardcoded number.
"""
from __future__ import annotations

import datetime
import statistics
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
            CREATE TABLE IF NOT EXISTS account_baselines (
                id              INT AUTO_INCREMENT PRIMARY KEY,
                account_id      INT NOT NULL,
                metric          VARCHAR(64) NOT NULL,
                sample_count    INT NOT NULL DEFAULT 0,
                mean            DECIMAL(14,4),
                stddev          DECIMAL(14,4),
                p25             DECIMAL(14,4),
                p50             DECIMAL(14,4),
                p75             DECIMAL(14,4),
                recalculated_at DATETIME NOT NULL,
                UNIQUE KEY uq_account_metric (account_id, metric)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """))
        db.session.commit()
        _TABLE_CHECKED = True
    except Exception as exc:
        current_app.logger.debug("account_baselines table check: %s", exc)
        _TABLE_CHECKED = True


def recalculate_baselines(account_id: int) -> dict:
    """
    Compute baselines from last 90 days of data for this account.
    Groups by ISO week so each data point = one week of performance.
    Returns dict of metric -> {mean, stddev, sample_count}.
    Call this weekly (or on first visit after 7+ days stale).
    """
    _ensure_table()
    since = (datetime.datetime.utcnow() - datetime.timedelta(days=90)).date()
    results = {}

    # --- Google Ads weekly metrics ---
    try:
        rows = db.session.execute(text("""
            SELECT
                YEARWEEK(d.date, 1)                              AS wk,
                SUM(d.cost_micros) / 1000000                     AS spend,
                SUM(d.conversions)                               AS convs,
                SUM(d.clicks)                                    AS clicks,
                SUM(d.impressions)                               AS impr,
                CASE WHEN SUM(d.conversions) > 0
                     THEN SUM(d.cost_micros)/1000000/SUM(d.conversions)
                     ELSE NULL END                               AS cpa,
                CASE WHEN SUM(d.impressions) > 0
                     THEN SUM(d.clicks)*100.0/SUM(d.impressions)
                     ELSE NULL END                               AS ctr
            FROM gads_stats_daily d
            JOIN ads_campaigns c ON c.id = d.entity_id
            WHERE c.account_id = :aid
              AND d.entity_type = 'campaign'
              AND d.date >= :since
            GROUP BY YEARWEEK(d.date, 1)
            HAVING SUM(d.cost_micros) > 0
            ORDER BY wk
        """), {"aid": account_id, "since": since}).fetchall()

        if rows:
            spends = [float(r[1]) for r in rows if r[1]]
            convs  = [float(r[2]) for r in rows if r[2]]
            clicks = [float(r[3]) for r in rows if r[3]]
            impr   = [float(r[4]) for r in rows if r[4]]
            cpas   = [float(r[5]) for r in rows if r[5]]
            ctrs   = [float(r[6]) for r in rows if r[6]]

            for metric_name, values in [
                ("gads_weekly_spend",  spends),
                ("gads_weekly_convs",  convs),
                ("gads_weekly_clicks", clicks),
                ("gads_weekly_impr",   impr),
                ("gads_weekly_cpa",    cpas),
                ("gads_weekly_ctr",    ctrs),
            ]:
                if len(values) >= 3:
                    results[metric_name] = _stats(values)
    except Exception as exc:
        current_app.logger.debug("baseline gads error: %s", exc)

    # --- GMB weekly review counts ---
    try:
        rows = db.session.execute(text("""
            SELECT YEARWEEK(created_at, 1) AS wk, COUNT(*) AS n
            FROM gmb_reviews
            WHERE account_id = :aid AND created_at >= :since
            GROUP BY YEARWEEK(created_at, 1)
        """), {"aid": account_id, "since": since}).fetchall()
        if rows and len(rows) >= 3:
            results["gmb_weekly_reviews"] = _stats([float(r[1]) for r in rows])
    except Exception:
        pass

    # --- LSA weekly lead counts ---
    try:
        rows = db.session.execute(text("""
            SELECT YEARWEEK(lead_ts, 1) AS wk, COUNT(*) AS n
            FROM glsa_leads
            WHERE account_id = :aid AND lead_ts >= :since
            GROUP BY YEARWEEK(lead_ts, 1)
        """), {"aid": account_id, "since": since}).fetchall()
        if rows and len(rows) >= 3:
            results["lsa_weekly_leads"] = _stats([float(r[1]) for r in rows])
    except Exception:
        pass

    # Persist to DB
    now = datetime.datetime.utcnow()
    for metric, s in results.items():
        try:
            db.session.execute(text("""
                INSERT INTO account_baselines
                    (account_id, metric, sample_count, mean, stddev, p25, p50, p75, recalculated_at)
                VALUES
                    (:aid, :metric, :n, :mean, :std, :p25, :p50, :p75, :now)
                ON DUPLICATE KEY UPDATE
                    sample_count    = VALUES(sample_count),
                    mean            = VALUES(mean),
                    stddev          = VALUES(stddev),
                    p25             = VALUES(p25),
                    p50             = VALUES(p50),
                    p75             = VALUES(p75),
                    recalculated_at = VALUES(recalculated_at)
            """), {"aid": account_id, "metric": metric, "n": s["n"],
                   "mean": s["mean"], "std": s["stddev"],
                   "p25": s["p25"], "p50": s["p50"], "p75": s["p75"], "now": now})
        except Exception as exc:
            current_app.logger.debug("baseline persist %s: %s", metric, exc)
    try:
        db.session.commit()
    except Exception:
        db.session.rollback()

    return results


def get_baseline(account_id: int, metric: str) -> Optional[dict]:
    """Return stored baseline stats for a metric, or None if not enough history."""
    _ensure_table()
    try:
        row = db.session.execute(text("""
            SELECT mean, stddev, p25, p50, p75, sample_count, recalculated_at
            FROM account_baselines
            WHERE account_id = :aid AND metric = :metric
        """), {"aid": account_id, "metric": metric}).fetchone()
        if not row or row[0] is None:
            return None
        return {
            "mean":      float(row[0]),
            "stddev":    float(row[1]) if row[1] else 0.0,
            "p25":       float(row[2]) if row[2] else None,
            "p50":       float(row[3]) if row[3] else None,
            "p75":       float(row[4]) if row[4] else None,
            "n":         int(row[5]),
            "refreshed": row[6],
        }
    except Exception as exc:
        current_app.logger.debug("get_baseline error: %s", exc)
        return None


def is_anomaly(
    account_id: int,
    metric: str,
    current_value: float,
    threshold_std: float = 2.0,
    direction: str = "either",
) -> dict:
    """
    Returns whether current_value is anomalous vs the account's baseline.

    direction="high"   -> alert only if value is unusually HIGH (e.g. CPA spike)
    direction="low"    -> alert only if value is unusually LOW (e.g. conversion drop)
    direction="either" -> alert either way

    Returns:
        {"anomaly": bool, "direction": "high"|"low"|None,
         "severity": "critical"|"warning"|None,
         "z_score": float, "baseline_mean": float, "baseline_std": float}
    """
    baseline = get_baseline(account_id, metric)
    if baseline is None or baseline["stddev"] == 0 or baseline["n"] < 4:
        return {"anomaly": False, "direction": None, "severity": None,
                "z_score": None, "baseline_mean": None, "baseline_std": None}

    mean   = baseline["mean"]
    stddev = baseline["stddev"]
    z      = (current_value - mean) / stddev

    is_high = z > threshold_std
    is_low  = z < -threshold_std

    anomaly  = False
    anom_dir = None
    severity = None

    if direction in ("high", "either") and is_high:
        anomaly  = True
        anom_dir = "high"
        severity = "critical" if z > threshold_std * 1.5 else "warning"
    elif direction in ("low", "either") and is_low:
        anomaly  = True
        anom_dir = "low"
        severity = "critical" if z < -threshold_std * 1.5 else "warning"

    return {
        "anomaly":       anomaly,
        "direction":     anom_dir,
        "severity":      severity,
        "z_score":       round(z, 2),
        "baseline_mean": round(mean, 2),
        "baseline_std":  round(stddev, 2),
    }


def needs_recalculation(account_id: int) -> bool:
    """True if baselines are missing or older than 7 days."""
    _ensure_table()
    try:
        row = db.session.execute(text("""
            SELECT MAX(recalculated_at) FROM account_baselines
            WHERE account_id = :aid
        """), {"aid": account_id}).scalar()
        if row is None:
            return True
        return (datetime.datetime.utcnow() - row).days >= 7
    except Exception:
        return True


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _stats(values: list) -> dict:
    values = sorted(values)
    n    = len(values)
    mean = statistics.mean(values)
    std  = statistics.stdev(values) if n >= 2 else 0.0
    p25  = values[max(0, int(n * 0.25))]
    p50  = values[max(0, int(n * 0.50))]
    p75  = values[max(0, int(n * 0.75))]
    return {"n": n, "mean": mean, "stddev": std, "p25": p25, "p50": p50, "p75": p75}
