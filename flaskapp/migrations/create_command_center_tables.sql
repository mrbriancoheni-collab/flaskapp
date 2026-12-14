-- Google Ads Command Center tables
-- Run once against your database (safe — all CREATE TABLE IF NOT EXISTS)

-- Managed accounts (one row per client Google Ads account)
CREATE TABLE IF NOT EXISTS cc_managed_accounts (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(200) NOT NULL,
    google_customer_id VARCHAR(32) NOT NULL,
    manager_customer_id VARCHAR(32) NULL,
    industry VARCHAR(100) NULL DEFAULT 'home_services',
    timezone VARCHAR(50) NULL DEFAULT 'America/New_York',
    plan_monthly_cents INT NULL,
    plan_start DATE NULL,
    allowable_cpbj_cents INT NULL,
    monthly_ad_budget_cents INT NULL,
    baseline_leads FLOAT NULL,
    baseline_cpc_cents INT NULL,
    baseline_conv_rate FLOAT NULL,
    baseline_cpql_cents INT NULL,
    min_volume_leads INT NULL,
    min_volume_clicks INT NULL,
    threshold_lead_drop_pct FLOAT NULL,
    threshold_cpc_rise_pct FLOAT NULL,
    threshold_cpql_rise_pct FLOAT NULL,
    threshold_conv_drop_pct FLOAT NULL,
    threshold_intent_share_min FLOAT NULL,
    missed_call_threshold_pct FLOAT NULL DEFAULT 0.15,
    -- Link to shared data layer (gads_stats_daily uses this as account_id)
    platform_account_id INT NULL,
    google_ads_auth_id INT NULL,
    last_sync_at DATETIME NULL,
    last_sync_error TEXT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    notes TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_cc_managed_accounts_customer_id (google_customer_id),
    INDEX idx_cc_managed_accounts_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Daily metrics snapshots
CREATE TABLE IF NOT EXISTS cc_metrics_snapshots (
    id INT NOT NULL AUTO_INCREMENT,
    managed_account_id INT NOT NULL,
    snapshot_date DATE NOT NULL,
    impressions INT NULL,
    clicks INT NULL,
    spend_cents INT NULL,
    conversions FLOAT NULL,
    calls_total INT NULL,
    calls_missed INT NULL,
    leads_qualified INT NULL,
    booked_jobs_count INT NULL,
    cpc_cents INT NULL,
    conv_rate FLOAT NULL,
    cpql_cents INT NULL,
    cpbj_cents INT NULL,
    intent_share FLOAT NULL,
    budget_lost_share FLOAT NULL,
    rank_lost_share FLOAT NULL,
    impression_share FLOAT NULL,
    tracking_healthy TINYINT(1) NULL,
    pull_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_cc_snapshot_account_date (managed_account_id, snapshot_date),
    INDEX idx_cc_snapshots_account (managed_account_id),
    INDEX idx_cc_snapshots_date (snapshot_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Account flags
CREATE TABLE IF NOT EXISTS cc_account_flags (
    id INT NOT NULL AUTO_INCREMENT,
    managed_account_id INT NOT NULL,
    vital_key VARCHAR(40) NOT NULL,
    severity VARCHAR(10) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'active',
    first_seen DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    last_seen DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    consecutive_checks INT NOT NULL DEFAULT 1,
    hint TEXT NULL,
    snooze_reason TEXT NULL,
    snooze_until DATETIME NULL,
    current_value FLOAT NULL,
    baseline_value FLOAT NULL,
    pct_change FLOAT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_cc_flag_account_vital (managed_account_id, vital_key),
    INDEX idx_cc_flags_account (managed_account_id),
    INDEX idx_cc_flags_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Search term decisions
CREATE TABLE IF NOT EXISTS cc_search_terms (
    id INT NOT NULL AUTO_INCREMENT,
    managed_account_id INT NOT NULL,
    google_campaign_id VARCHAR(64) NULL,
    campaign_name VARCHAR(200) NULL,
    term VARCHAR(500) NOT NULL,
    impressions INT NULL,
    clicks INT NULL,
    cost_cents INT NULL,
    conversions FLOAT NULL,
    intent_tier INT NULL,
    decision VARCHAR(20) NULL DEFAULT 'pending',
    decided_at DATETIME NULL,
    decided_by VARCHAR(100) NULL,
    applied_at DATETIME NULL,
    first_seen DATE NULL,
    last_seen DATE NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    INDEX idx_cc_terms_account (managed_account_id),
    INDEX idx_cc_terms_decision (decision),
    INDEX idx_cc_terms_tier (intent_tier)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Change log
CREATE TABLE IF NOT EXISTS cc_change_log (
    id INT NOT NULL AUTO_INCREMENT,
    managed_account_id INT NOT NULL,
    changed_by VARCHAR(100) NULL,
    change_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    before_value TEXT NULL,
    after_value TEXT NULL,
    google_resource VARCHAR(200) NULL,
    applied_at DATETIME NULL,
    undone_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    INDEX idx_cc_changelog_account (managed_account_id),
    INDEX idx_cc_changelog_created (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Approval requests
CREATE TABLE IF NOT EXISTS cc_approval_requests (
    id INT NOT NULL AUTO_INCREMENT,
    managed_account_id INT NOT NULL,
    request_type VARCHAR(50) NOT NULL,
    description TEXT NOT NULL,
    proposed_change TEXT NULL,
    rationale TEXT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    requested_by VARCHAR(100) NULL,
    reviewed_by VARCHAR(100) NULL,
    reviewed_at DATETIME NULL,
    applied_at DATETIME NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    INDEX idx_cc_approvals_account (managed_account_id),
    INDEX idx_cc_approvals_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Ceiling tracker
CREATE TABLE IF NOT EXISTS cc_ceiling_tracker (
    id INT NOT NULL AUTO_INCREMENT,
    managed_account_id INT NOT NULL,
    google_campaign_id VARCHAR(64) NULL,
    campaign_name VARCHAR(200) NULL,
    week_start DATE NOT NULL,
    spend_cents INT NULL,
    conversions FLOAT NULL,
    marginal_cpl_cents INT NULL,
    at_ceiling TINYINT(1) NULL DEFAULT 0,
    budget_lost_share FLOAT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    UNIQUE KEY uq_cc_ceiling_account_campaign_week (managed_account_id, google_campaign_id, week_start),
    INDEX idx_cc_ceiling_account (managed_account_id),
    INDEX idx_cc_ceiling_week (week_start)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Booked jobs
CREATE TABLE IF NOT EXISTS cc_booked_jobs (
    id INT NOT NULL AUTO_INCREMENT,
    managed_account_id INT NOT NULL,
    job_date DATE NOT NULL,
    source VARCHAR(100) NULL,
    gclid VARCHAR(100) NULL,
    revenue_cents INT NULL,
    ad_cost_cents INT NULL,
    import_batch VARCHAR(50) NULL,
    notes TEXT NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (id),
    INDEX idx_cc_jobs_account (managed_account_id),
    INDEX idx_cc_jobs_date (job_date),
    INDEX idx_cc_jobs_gclid (gclid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
