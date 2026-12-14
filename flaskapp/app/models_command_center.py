# app/models_command_center.py
"""
Admin Google Ads Command Center – data models.

Manages up to 100 client Google Ads accounts from a single operator view.
Separate from the user-facing models_ads.py tables.
"""
from __future__ import annotations

import datetime as dt
from app import db


def utcnow():
    return dt.datetime.utcnow()


# ---------------------------------------------------------------------------
# Managed Account (one row per client Google Ads account)
# ---------------------------------------------------------------------------

class ManagedAccount(db.Model):
    __tablename__ = "cc_managed_accounts"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    google_customer_id = db.Column(db.String(32), nullable=False, unique=True)
    manager_customer_id = db.Column(db.String(32), nullable=True)   # MCC CID
    industry = db.Column(db.String(100), nullable=True, default="home_services")
    timezone = db.Column(db.String(50), nullable=True, default="America/New_York")

    # Plan / billing
    plan_monthly_cents = db.Column(db.Integer, nullable=True)        # e.g. 25000 = $250/mo
    plan_start = db.Column(db.Date, nullable=True)

    # Targets (operator-set)
    allowable_cpbj_cents = db.Column(db.Integer, nullable=True)      # max cost per booked job
    monthly_ad_budget_cents = db.Column(db.Integer, nullable=True)   # client's Google Ads budget

    # Baselines (auto-computed or manually set)
    baseline_leads = db.Column(db.Float, nullable=True)              # 28-day qualified lead baseline
    baseline_cpc_cents = db.Column(db.Integer, nullable=True)
    baseline_conv_rate = db.Column(db.Float, nullable=True)          # 0.0–1.0
    baseline_cpql_cents = db.Column(db.Integer, nullable=True)

    # Flag thresholds (configurable per account; NULL = use portfolio defaults)
    min_volume_leads = db.Column(db.Integer, nullable=True)          # min leads before flagging
    min_volume_clicks = db.Column(db.Integer, nullable=True)         # min clicks before flagging
    threshold_lead_drop_pct = db.Column(db.Float, nullable=True)     # e.g. 0.10 = 10%
    threshold_cpc_rise_pct = db.Column(db.Float, nullable=True)
    threshold_cpql_rise_pct = db.Column(db.Float, nullable=True)
    threshold_conv_drop_pct = db.Column(db.Float, nullable=True)
    threshold_intent_share_min = db.Column(db.Float, nullable=True)  # e.g. 0.70

    # Missed call threshold (percent)
    missed_call_threshold_pct = db.Column(db.Float, nullable=True, default=0.15)

    # Link to the shared data layer -----------------------------------------
    # platform_account_id: local accounts.id used as the namespace in gads_stats_daily,
    # ads_campaigns, etc.  Set to an existing user's account for user-connected
    # accounts, or to a shadow account auto-created for standalone managed clients.
    # ALL sync, ML, and agent work keys off this id — the command center is just
    # an admin view on top of the same data.
    platform_account_id = db.Column(db.Integer, nullable=True, index=True)

    # google_ads_auth_id: points to the google_ads_auth row that holds the refresh
    # token for this account.  For user-connected accounts this is their own auth;
    # for standalone accounts this points to an auth row using the MCC refresh token.
    google_ads_auth_id = db.Column(db.Integer, nullable=True, index=True)

    # last_sync_at: when data was last pulled from the API for this account
    last_sync_at = db.Column(db.DateTime, nullable=True)
    last_sync_error = db.Column(db.Text, nullable=True)

    status = db.Column(db.String(20), nullable=False, default="active")  # active|paused|churned
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=utcnow, onupdate=utcnow, nullable=False)

    flags = db.relationship("AccountFlag", backref="account", cascade="all, delete-orphan", lazy="dynamic")
    snapshots = db.relationship("AccountMetricsSnapshot", backref="account", cascade="all, delete-orphan", lazy="dynamic")
    booked_jobs = db.relationship("BookedJob", backref="account", cascade="all, delete-orphan", lazy="dynamic")
    approval_requests = db.relationship("ApprovalRequest", backref="account", cascade="all, delete-orphan", lazy="dynamic")

    @property
    def active_flags(self):
        return self.flags.filter_by(status="active").all()

    @property
    def has_red_flag(self):
        return self.flags.filter_by(status="active", severity="red").count() > 0

    @property
    def has_amber_flag(self):
        return self.flags.filter_by(status="active", severity="amber").count() > 0

    def __repr__(self):
        return f"<ManagedAccount {self.id} {self.name!r}>"


# ---------------------------------------------------------------------------
# Daily metrics snapshot (pulled nightly from Google Ads API)
# ---------------------------------------------------------------------------

class AccountMetricsSnapshot(db.Model):
    __tablename__ = "cc_metrics_snapshots"

    id = db.Column(db.Integer, primary_key=True)
    managed_account_id = db.Column(db.Integer, db.ForeignKey("cc_managed_accounts.id"), nullable=False, index=True)
    snapshot_date = db.Column(db.Date, nullable=False, index=True)

    # Traffic
    impressions = db.Column(db.Integer, nullable=True)
    clicks = db.Column(db.Integer, nullable=True)
    spend_cents = db.Column(db.Integer, nullable=True)         # micros / 10000

    # Outcomes
    conversions = db.Column(db.Float, nullable=True)
    calls_total = db.Column(db.Integer, nullable=True)
    calls_missed = db.Column(db.Integer, nullable=True)
    leads_qualified = db.Column(db.Integer, nullable=True)     # from booked_jobs / CRM import
    booked_jobs_count = db.Column(db.Integer, nullable=True)   # from CRM import

    # Computed rates
    cpc_cents = db.Column(db.Integer, nullable=True)
    conv_rate = db.Column(db.Float, nullable=True)
    cpql_cents = db.Column(db.Integer, nullable=True)
    cpbj_cents = db.Column(db.Integer, nullable=True)

    # Health signals
    intent_share = db.Column(db.Float, nullable=True)          # 0.0–1.0, spend on tier-1 terms
    budget_lost_share = db.Column(db.Float, nullable=True)     # impression share lost to budget
    rank_lost_share = db.Column(db.Float, nullable=True)       # impression share lost to rank
    impression_share = db.Column(db.Float, nullable=True)

    tracking_healthy = db.Column(db.Boolean, nullable=True)    # calls+forms firing

    pull_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("managed_account_id", "snapshot_date", name="uq_cc_snapshot_account_date"),
    )


# ---------------------------------------------------------------------------
# Flag records
# ---------------------------------------------------------------------------

VITAL_KEYS = [
    "lead_volume", "cpc", "cpql", "conv_rate", "cpbj",
    "spend_pace", "tracking_health", "intent_share",
    "impression_share", "missed_call_rate",
]

class AccountFlag(db.Model):
    __tablename__ = "cc_account_flags"

    id = db.Column(db.Integer, primary_key=True)
    managed_account_id = db.Column(db.Integer, db.ForeignKey("cc_managed_accounts.id"), nullable=False, index=True)
    vital_key = db.Column(db.String(40), nullable=False)         # from VITAL_KEYS
    severity = db.Column(db.String(10), nullable=False)          # amber | red
    status = db.Column(db.String(20), nullable=False, default="active")  # active | snoozed | resolved

    first_seen = db.Column(db.DateTime, default=utcnow, nullable=False)
    last_seen = db.Column(db.DateTime, default=utcnow, nullable=False)
    consecutive_checks = db.Column(db.Integer, nullable=False, default=1)

    hint = db.Column(db.Text, nullable=True)                     # human-readable explanation
    snooze_reason = db.Column(db.Text, nullable=True)
    snooze_until = db.Column(db.DateTime, nullable=True)

    current_value = db.Column(db.Float, nullable=True)
    baseline_value = db.Column(db.Float, nullable=True)
    pct_change = db.Column(db.Float, nullable=True)

    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("managed_account_id", "vital_key", name="uq_cc_flag_account_vital"),
    )


# ---------------------------------------------------------------------------
# Search term decisions
# ---------------------------------------------------------------------------

class SearchTermRecord(db.Model):
    __tablename__ = "cc_search_terms"

    id = db.Column(db.Integer, primary_key=True)
    managed_account_id = db.Column(db.Integer, db.ForeignKey("cc_managed_accounts.id"), nullable=False, index=True)
    google_campaign_id = db.Column(db.String(64), nullable=True)
    campaign_name = db.Column(db.String(200), nullable=True)

    term = db.Column(db.String(500), nullable=False)
    impressions = db.Column(db.Integer, nullable=True)
    clicks = db.Column(db.Integer, nullable=True)
    cost_cents = db.Column(db.Integer, nullable=True)
    conversions = db.Column(db.Float, nullable=True)

    intent_tier = db.Column(db.Integer, nullable=True)           # 1=purchase, 2=research, 3=waste
    decision = db.Column(db.String(20), nullable=True, default="pending")  # pending|keep|negate|review
    decided_at = db.Column(db.DateTime, nullable=True)
    decided_by = db.Column(db.String(100), nullable=True)
    applied_at = db.Column(db.DateTime, nullable=True)           # when negative was actually added

    first_seen = db.Column(db.Date, nullable=True)
    last_seen = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


# ---------------------------------------------------------------------------
# Change log
# ---------------------------------------------------------------------------

class ChangeLogEntry(db.Model):
    __tablename__ = "cc_change_log"

    id = db.Column(db.Integer, primary_key=True)
    managed_account_id = db.Column(db.Integer, db.ForeignKey("cc_managed_accounts.id"), nullable=False, index=True)
    changed_by = db.Column(db.String(100), nullable=True)         # admin user email
    change_type = db.Column(db.String(50), nullable=False)         # budget|negative|pause|bid|other
    description = db.Column(db.Text, nullable=False)
    before_value = db.Column(db.Text, nullable=True)
    after_value = db.Column(db.Text, nullable=True)
    google_resource = db.Column(db.String(200), nullable=True)     # Google Ads resource name
    applied_at = db.Column(db.DateTime, nullable=True)
    undone_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


# ---------------------------------------------------------------------------
# Approval requests (Phase 3 write-backs)
# ---------------------------------------------------------------------------

class ApprovalRequest(db.Model):
    __tablename__ = "cc_approval_requests"

    id = db.Column(db.Integer, primary_key=True)
    managed_account_id = db.Column(db.Integer, db.ForeignKey("cc_managed_accounts.id"), nullable=False, index=True)
    request_type = db.Column(db.String(50), nullable=False)        # budget|negative|pause|bid
    description = db.Column(db.Text, nullable=False)
    proposed_change = db.Column(db.Text, nullable=True)            # JSON
    rationale = db.Column(db.Text, nullable=True)

    status = db.Column(db.String(20), nullable=False, default="pending")  # pending|approved|rejected
    requested_by = db.Column(db.String(100), nullable=True)
    reviewed_by = db.Column(db.String(100), nullable=True)
    reviewed_at = db.Column(db.DateTime, nullable=True)
    applied_at = db.Column(db.DateTime, nullable=True)

    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)


# ---------------------------------------------------------------------------
# Ceiling tracker (marginal return on added spend per campaign)
# ---------------------------------------------------------------------------

class CeilingTrackerEntry(db.Model):
    __tablename__ = "cc_ceiling_tracker"

    id = db.Column(db.Integer, primary_key=True)
    managed_account_id = db.Column(db.Integer, db.ForeignKey("cc_managed_accounts.id"), nullable=False, index=True)
    google_campaign_id = db.Column(db.String(64), nullable=True)
    campaign_name = db.Column(db.String(200), nullable=True)
    week_start = db.Column(db.Date, nullable=False, index=True)

    spend_cents = db.Column(db.Integer, nullable=True)
    conversions = db.Column(db.Float, nullable=True)
    marginal_cpl_cents = db.Column(db.Integer, nullable=True)      # cost of last 10% of leads
    at_ceiling = db.Column(db.Boolean, nullable=True, default=False)
    budget_lost_share = db.Column(db.Float, nullable=True)

    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)

    __table_args__ = (
        db.UniqueConstraint("managed_account_id", "google_campaign_id", "week_start",
                            name="uq_cc_ceiling_account_campaign_week"),
    )


# ---------------------------------------------------------------------------
# Booked jobs (source of truth; imported from CRM or CSV)
# ---------------------------------------------------------------------------

class BookedJob(db.Model):
    __tablename__ = "cc_booked_jobs"

    id = db.Column(db.Integer, primary_key=True)
    managed_account_id = db.Column(db.Integer, db.ForeignKey("cc_managed_accounts.id"), nullable=False, index=True)

    job_date = db.Column(db.Date, nullable=False, index=True)
    source = db.Column(db.String(100), nullable=True)             # "google_ads" | "organic" | "referral"
    gclid = db.Column(db.String(100), nullable=True)              # for offline conversion upload
    revenue_cents = db.Column(db.Integer, nullable=True)
    ad_cost_cents = db.Column(db.Integer, nullable=True)          # attributed ad spend

    import_batch = db.Column(db.String(50), nullable=True)        # batch identifier for CSV imports
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=utcnow, nullable=False)
