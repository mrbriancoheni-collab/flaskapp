# app/services/cc_sync.py
"""
Command Center sync bridge.

Each ManagedAccount has a platform_account_id — a local accounts.id used as
the data namespace in gads_stats_daily, ads_campaigns, etc.

For user-connected accounts:  platform_account_id = their existing accounts.id.
For standalone managed accounts: we auto-create a minimal shadow accounts row,
set google_ads_customer_id on it, and store their MCC refresh token in google_ads_auth.

This means ALL sync, ML feature pipelines, and AI agents see every managed account
as a first-class platform account.  The command center is just an admin view.

Sync flow per account:
  1. Run existing sync_account(platform_account_id) → gads_stats_daily, ads_campaigns, ...
  2. Aggregate that day's gads_stats_daily into cc_metrics_snapshots (derived snapshot)
  3. Update ManagedAccount.last_sync_at
"""
from __future__ import annotations

import logging
from datetime import date, datetime, timedelta
from typing import Any, Dict, Optional

from app import db
from app.models_command_center import AccountMetricsSnapshot, ManagedAccount

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Shadow account provisioning
# ---------------------------------------------------------------------------

def provision_platform_account(managed: ManagedAccount, mcc_refresh_token: str) -> int:
    """
    For standalone managed accounts (not existing platform users):
    - Create (or find) a minimal accounts row with google_ads_customer_id set
    - Create (or find) a google_ads_auth row using the MCC refresh token
    - Set managed.platform_account_id and managed.google_ads_auth_id

    Returns the platform_account_id.
    """
    from app.models import Account
    from app.models import GoogleAdsAuth
    from app.services.crypto import encrypt

    # Idempotent: re-use existing shadow account if already provisioned
    if managed.platform_account_id:
        return managed.platform_account_id

    # Find or create a shadow Account row
    existing = Account.query.filter(
        db.or_(
            db.cast(Account.id, db.String).like(str(managed.id) + ":%"),
        )
    ).first()

    # Simpler: look by customer_id stored on the account
    from sqlalchemy import text
    row = db.session.execute(
        text("SELECT id FROM accounts WHERE google_ads_customer_id = :cid LIMIT 1"),
        {"cid": managed.google_customer_id}
    ).mappings().first()

    if row:
        acct_id = row["id"]
    else:
        # Create a minimal shadow account for this managed client
        shadow = Account(
            name=managed.name,
            status="managed_client",
            plan="managed",
        )
        db.session.add(shadow)
        db.session.flush()

        # Set google_ads_customer_id on the new account
        db.session.execute(
            text("""
                UPDATE accounts
                SET google_ads_customer_id = :cid,
                    google_ads_manager_id  = :mgr
                WHERE id = :aid
            """),
            {
                "cid": managed.google_customer_id,
                "mgr": managed.manager_customer_id or "",
                "aid": shadow.id,
            }
        )
        acct_id = shadow.id

    # Create / update google_ads_auth row for this account
    auth = GoogleAdsAuth.query.filter_by(account_id=acct_id).first()
    if auth is None:
        auth = GoogleAdsAuth(
            account_id=acct_id,
            user_id=1,  # admin sentinel
            customer_id=managed.google_customer_id,
            manager_customer_id=managed.manager_customer_id or None,
            refresh_token=encrypt(mcc_refresh_token),
        )
        db.session.add(auth)
    else:
        auth.customer_id = managed.google_customer_id
        auth.manager_customer_id = managed.manager_customer_id or None
        # Only update refresh token if explicitly re-provided
        if mcc_refresh_token:
            auth.refresh_token = encrypt(mcc_refresh_token)

    db.session.flush()

    managed.platform_account_id = acct_id
    managed.google_ads_auth_id = auth.id
    db.session.commit()

    logger.info(
        "Provisioned shadow account %s for managed account %s (%s)",
        acct_id, managed.id, managed.google_customer_id,
    )
    return acct_id


def link_to_platform_account(managed: ManagedAccount, platform_account_id: int) -> None:
    """Link a managed account to an existing platform user's account."""
    from app.models import Account, GoogleAdsAuth

    acct = Account.query.get(platform_account_id)
    if not acct:
        raise ValueError(f"Account {platform_account_id} not found")

    auth = GoogleAdsAuth.query.filter_by(account_id=platform_account_id).first()

    managed.platform_account_id = platform_account_id
    managed.google_ads_auth_id = auth.id if auth else None
    db.session.commit()
    logger.info(
        "Linked managed account %s to platform account %s",
        managed.id, platform_account_id,
    )


# ---------------------------------------------------------------------------
# Sync
# ---------------------------------------------------------------------------

def sync_managed_account(managed: ManagedAccount, days: int = 30) -> Dict[str, Any]:
    """
    Sync one managed account:
      1. Run the existing google_ads_sync.sync_account() — writes to gads_stats_daily etc.
      2. Aggregate results into cc_metrics_snapshots.

    Returns the sync summary dict from sync_account plus command center fields.
    """
    if not managed.platform_account_id:
        return {"error": "No platform_account_id set. Provision or link this account first."}

    from app.services.google_ads_sync import sync_account

    logger.info("Syncing managed account %s (platform_account_id=%s)", managed.id, managed.platform_account_id)

    # --- Step 1: existing full sync to gads_stats_daily etc. ---
    try:
        summary = sync_account(managed.platform_account_id, days=days)
    except Exception as exc:
        managed.last_sync_error = str(exc)
        db.session.commit()
        logger.exception("sync_account failed for managed account %s", managed.id)
        return {"error": str(exc)}

    if summary.get("errors"):
        managed.last_sync_error = "; ".join(summary["errors"])
    else:
        managed.last_sync_error = None

    # --- Step 2: derive cc_metrics_snapshots from gads_stats_daily ---
    try:
        _rebuild_snapshots(managed, days=days)
    except Exception as exc:
        logger.exception("rebuild_snapshots failed for managed account %s", managed.id)
        summary["snapshot_error"] = str(exc)

    managed.last_sync_at = datetime.utcnow()
    db.session.commit()

    summary["managed_account_id"] = managed.id
    return summary


def sync_all_managed_accounts(days: int = 2) -> Dict[str, Any]:
    """Sync all active managed accounts. Called from nightly cron."""
    accounts = ManagedAccount.query.filter_by(status="active").all()
    results = {}
    for acct in accounts:
        try:
            results[acct.id] = sync_managed_account(acct, days=days)
        except Exception as exc:
            results[acct.id] = {"error": str(exc)}
            logger.exception("Failed to sync managed account %s", acct.id)
    return results


# ---------------------------------------------------------------------------
# Snapshot aggregation
# ---------------------------------------------------------------------------

def _rebuild_snapshots(managed: ManagedAccount, days: int = 30) -> None:
    """
    Aggregate account-level rows from gads_stats_daily into cc_metrics_snapshots.
    One snapshot row per day, summing across all campaigns.
    """
    from sqlalchemy import text

    end = date.today()
    start = end - timedelta(days=days)

    rows = db.session.execute(
        text("""
            SELECT
                date,
                SUM(impressions)   AS impressions,
                SUM(clicks)        AS clicks,
                SUM(cost_micros)   AS cost_micros,
                SUM(conversions)   AS conversions,
                AVG(search_impr_share) AS impression_share,
                AVG(lost_is_budget)    AS budget_lost_share,
                AVG(lost_is_rank)      AS rank_lost_share
            FROM gads_stats_daily
            WHERE account_id = :aid
              AND entity_type = 'campaign'
              AND date >= :start
              AND date <= :end
            GROUP BY date
        """),
        {"aid": managed.platform_account_id, "start": start, "end": end}
    ).mappings().all()

    # Also pull booked job counts for CPbJ calculation
    booked_by_date: Dict[date, int] = {}
    bj_rows = db.session.execute(
        text("""
            SELECT job_date, COUNT(*) AS cnt
            FROM cc_booked_jobs
            WHERE managed_account_id = :mid
              AND job_date >= :start AND job_date <= :end
            GROUP BY job_date
        """),
        {"mid": managed.id, "start": start, "end": end}
    ).mappings().all()
    for r in bj_rows:
        booked_by_date[r["job_date"]] = r["cnt"]

    for row in rows:
        snap_date = row["date"]
        clicks = row["clicks"] or 0
        cost_micros = row["cost_micros"] or 0
        conversions = row["conversions"] or 0.0
        cost_cents = cost_micros // 10000  # micros → cents

        cpc_cents = int(cost_cents / clicks) if clicks > 0 else None
        conv_rate = conversions / clicks if clicks > 0 else None
        leads = int(conversions)  # treat GA conversions as leads until CRM data imported
        booked = booked_by_date.get(snap_date, 0)
        cpbj_cents = int(cost_cents / booked) if booked > 0 else None
        cpql_cents = int(cost_cents / leads) if leads > 0 else None

        existing = AccountMetricsSnapshot.query.filter_by(
            managed_account_id=managed.id,
            snapshot_date=snap_date,
        ).first()

        if existing is None:
            existing = AccountMetricsSnapshot(
                managed_account_id=managed.id,
                snapshot_date=snap_date,
            )
            db.session.add(existing)

        existing.impressions = row["impressions"] or 0
        existing.clicks = clicks
        existing.spend_cents = cost_cents
        existing.conversions = conversions
        existing.leads_qualified = leads
        existing.booked_jobs_count = booked
        existing.cpc_cents = cpc_cents
        existing.conv_rate = conv_rate
        existing.cpql_cents = cpql_cents
        existing.cpbj_cents = cpbj_cents
        existing.impression_share = row["impression_share"]
        existing.budget_lost_share = row["budget_lost_share"]
        existing.rank_lost_share = row["rank_lost_share"]
        # tracking health: consider healthy if conversions or clicks > 0 for the day
        existing.tracking_healthy = (clicks > 0)

    db.session.commit()
    logger.info(
        "Rebuilt %d snapshots for managed account %s", len(rows), managed.id
    )


def rebuild_snapshots_for_account(managed_account_id: int, days: int = 90) -> None:
    """Public wrapper — rebuild cc_metrics_snapshots from raw stats. Use after bulk import."""
    managed = ManagedAccount.query.get(managed_account_id)
    if not managed:
        raise ValueError(f"ManagedAccount {managed_account_id} not found")
    _rebuild_snapshots(managed, days=days)
