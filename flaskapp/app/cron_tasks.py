# app/cron_tasks.py
from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional, List, Tuple

from sqlalchemy import text

from app import db
from app.models_wp import WPJob  # noqa: F401 — kept for ORM identity; process_wp_jobs delegates to wp._process_queue


# =========================
# Core CRON entrypoints
# =========================

def run_minutely(app, db):
    """Lightweight work every minute."""
    app.logger.info("[CRON] minutely tick at %s", datetime.utcnow().isoformat())

    # Process exactly one queued WP job per minute (keeps load steady)
    try:
        processed = process_wp_jobs(app)
        if processed:
            app.logger.info("[CRON] processed 1 WP job")
    except Exception:
        app.logger.exception("[CRON] process_wp_jobs failed")

    # Process email workflow enrollments (up to 50 per minute)
    try:
        from app.services.workflow_processor import process_workflow_enrollments
        emails_sent = process_workflow_enrollments(app, max_per_run=50)
        if emails_sent > 0:
            app.logger.info(f"[CRON] sent {emails_sent} workflow emails")
    except Exception:
        app.logger.exception("[CRON] process_workflow_enrollments failed")


def run_hourly(app, db):
    """Periodic housekeeping. Keep this light; heavy jobs belong in run_daily."""
    app.logger.info("[CRON] hourly tick at %s", datetime.utcnow().isoformat())

    try:
        from app.services.appointment_reminder_service import process_pending_appointment_reminders
        n = process_pending_appointment_reminders()
        if n:
            app.logger.info("[CRON] sent %s appointment reminders", n)
    except Exception:
        app.logger.exception("[CRON] appointment reminders failed")

    try:
        from app.cron_sms_hook import notify_pending_actions, check_cpl_spikes
        notify_pending_actions(app, db)
        check_cpl_spikes(app, db)
    except Exception:
        app.logger.exception("[CRON] SMS notifications failed")


def run_daily(app, db):
    """
    Daily heavy tasks.
    - Generates Google Business Profile monthly insights (at most every ~27 days per account).
    - Runs Google Ads advanced intelligence features
    """
    app.logger.info("[CRON] daily tick at %s", datetime.utcnow().isoformat())

    try:
        _run_daily_gmb_insights(app)
    except Exception:
        app.logger.exception("[CRON] GMB monthly insights run failed")

    # Run AI agents for Google Ads accounts
    try:
        _run_daily_ai_agents(app)
    except Exception:
        app.logger.exception("[CRON] AI agents run failed")

    # Run Google Ads advanced intelligence features
    try:
        _run_daily_google_ads_intelligence(app)
    except Exception:
        app.logger.exception("[CRON] Google Ads intelligence run failed")

    # ── Lead pipeline: crawl → enrich → email (weekdays only) ──
    if datetime.utcnow().weekday() not in (5, 6):
        # 1. Crawl: scrape Google/Maps for campaigns with a specific location or industry
        try:
            _run_daily_lead_crawl(app)
        except Exception:
            app.logger.exception("[CRON] Lead crawl failed")

        # 2. Enrich: find decision-maker emails for any unenriched leads
        try:
            _run_daily_lead_enrich(app)
        except Exception:
            app.logger.exception("[CRON] Lead enrich failed")

        # 3. Email blast: send next sequence step to all ready contacts
        try:
            _run_daily_email_blast(app)
        except Exception:
            app.logger.exception("[CRON] Email blast failed")

    # Estimate follow-up sequences (day 2 + day 5 nudges)
    try:
        from app.services.estimate_followup_service import process_pending_estimate_followups
        n = process_pending_estimate_followups()
        if n:
            app.logger.info("[CRON] sent %s estimate follow-ups", n)
    except Exception:
        app.logger.exception("[CRON] estimate follow-ups failed")

    # Invoice payment follow-ups (7 days after invoicing, if unpaid)
    try:
        from app.services.invoice_followup_service import process_pending_invoice_followups
        n = process_pending_invoice_followups()
        if n:
            app.logger.info("[CRON] sent %s invoice follow-ups", n)
    except Exception:
        app.logger.exception("[CRON] invoice follow-ups failed")

    # NPS satisfaction surveys (daily)
    try:
        from app.services.nps_service import process_pending_nps_surveys
        n = process_pending_nps_surveys()
        if n:
            app.logger.info("[CRON] sent %s NPS surveys", n)
    except Exception:
        app.logger.exception("[CRON] NPS surveys failed")

    # Referral requests (daily)
    try:
        from app.services.referral_service import process_pending_referral_requests
        n = process_pending_referral_requests()
        if n:
            app.logger.info("[CRON] sent %s referral requests", n)
    except Exception:
        app.logger.exception("[CRON] referral requests failed")

    # Reactivation / win-back campaign (Mondays only)
    if datetime.utcnow().weekday() == 0:
        try:
            from app.services.reactivation_service import process_reactivation_campaign
            n = process_reactivation_campaign()
            if n:
                app.logger.info("[CRON] sent %s reactivation messages", n)
        except Exception:
            app.logger.exception("[CRON] reactivation campaign failed")

    # Safety layer: rollback detection for all autonomous accounts
    try:
        _run_daily_safety_checks(app)
    except Exception:
        app.logger.exception("[CRON] Safety layer checks failed")

    # Send monthly Google Ads performance reports
    try:
        _run_monthly_google_ads_performance_emails(app)
    except Exception:
        app.logger.exception("[CRON] Google Ads monthly performance emails failed")

    # Weekly performance memory update (seasonal + geo patterns)
    try:
        _run_weekly_performance_memory(app)
    except Exception:
        app.logger.exception("[CRON] Performance memory update failed")

    # Weekly ML model retraining (runs on Sundays)
    try:
        _run_weekly_ml_training(app)
    except Exception:
        app.logger.exception("[CRON] ML model training failed")

    # Weekly AI Actions digest (runs on Mondays)
    try:
        _run_weekly_ai_actions_digest(app)
    except Exception:
        app.logger.exception("[CRON] AI actions digest failed")

    # Weekly SMS performance digest (runs on Mondays)
    try:
        _run_weekly_sms_digest(app)
    except Exception:
        app.logger.exception("[CRON] Weekly SMS digest failed")

    # Weekly SEO AI agents (content recommendations, freshness plan, roadmap)
    try:
        _run_weekly_seo_ai_agents(app)
    except Exception:
        app.logger.exception("[CRON] SEO AI agents failed")

    # Weekly freshness scan (runs Sunday, saves to SEOScanResult)
    try:
        _run_weekly_freshness_scan(app)
    except Exception:
        app.logger.exception("[CRON] Weekly freshness scan failed")

    # Weekly image SEO scan (runs Sunday, saves to SEOScanResult)
    try:
        _run_weekly_image_seo_scan(app)
    except Exception:
        app.logger.exception("[CRON] Weekly image SEO scan failed")

    # Daily: queue AI content jobs from topic cluster recommendations
    try:
        _run_daily_content_queue(app)
    except Exception:
        app.logger.exception("[CRON] Daily content queue failed")

    # Daily: refresh agent knowledge cache from approved external sources
    try:
        _run_daily_knowledge_refresh(app)
    except Exception:
        app.logger.exception("[CRON] Agent knowledge refresh failed")

    # Auto review requests: send to customers who completed jobs in the last 24 hours
    try:
        from app.reputation import _auto_queue_review_requests
        from app.models import Account
        accounts = Account.query.filter_by(status='active').all()
        total_sent = 0
        for acct in accounts:
            total_sent += _auto_queue_review_requests(acct.id)
        app.logger.info("[CRON] Auto review requests: sent %d request(s) across %d account(s)", total_sent, len(accounts))
    except Exception:
        app.logger.exception("[CRON] Auto review requests failed")

    # Social listening: crawl → score → draft → email for each enabled user
    try:
        _run_daily_social_listen(app)
    except Exception:
        app.logger.exception("[CRON] Social listen run failed")


# =========================
# WordPress job runner
# =========================

def process_wp_jobs(app) -> bool:
    """
    Process one queued WP job per site and return True if any were processed.
    Delegates to the wp module's _process_queue which handles publish and ai_generate kinds.
    """
    try:
        from app.models_wp import WPSite
        from app.wp import _process_queue
        sites = WPSite.query.all()
        any_processed = False
        for site in sites:
            result = _process_queue(max_jobs=1, site=site)
            if result.get("processed", 0) > 0:
                any_processed = True
        return any_processed
    except Exception:
        app.logger.exception("[CRON] process_wp_jobs failed")
        return False


# =========================
# GMB Monthly Insights
# =========================

def _run_daily_gmb_insights(app) -> None:
    """
    Generate OpenAI-powered GBP insights for eligible accounts.
    - Skips if OPENAI_API_KEY is missing.
    - Only runs for accounts that have a refreshable GBP token.
    - Per-account interval: >= 27 days since the last insights.
    - Per-run cap: GMB_INSIGHTS_MAX_PER_RUN (default 25).
    """
    # Feature flag
    enabled = app.config.get("GMB_INSIGHTS_ENABLED", True)
    if not enabled:
        app.logger.info("[CRON] GMB insights disabled (GMB_INSIGHTS_ENABLED=False)")
        return

    # Must have OpenAI configured
    if not (app.config.get("OPENAI_API_KEY")):
        app.logger.info("[CRON] GMB insights skipped (no OPENAI_API_KEY)")
        return

    max_per_run = int(app.config.get("GMB_INSIGHTS_MAX_PER_RUN", 25))
    lookback_days = int(app.config.get("GMB_INSIGHTS_INTERVAL_DAYS", 27))
    cutoff = datetime.utcnow() - timedelta(days=lookback_days)

    # Find accounts with GBP refresh tokens
    accounts = _accounts_with_gbp_tokens(max_candidates=200)
    if not accounts:
        app.logger.info("[CRON] No GBP-connected accounts to consider")
        return

    app.logger.info(
        "[CRON] Considering %d GBP-connected accounts for insights (interval >= %d days, cap=%d)",
        len(accounts), lookback_days, max_per_run
    )

    processed = 0
    for aid in accounts:
        if processed >= max_per_run:
            break
        try:
            last = _last_gmb_insights_time(aid)
            if last and last > cutoff:
                # Too recent; skip
                continue

            ok = _generate_gmb_insights_for_account(app, aid)
            if ok:
                processed += 1
        except Exception:
            app.logger.exception("[CRON] insights generation failed for account_id=%s", aid)

    app.logger.info("[CRON] GMB insights generated for %d account(s)", processed)


def _accounts_with_gbp_tokens(max_candidates: int = 200) -> List[int]:
    """
    Return a list of account_ids that have a GBP refresh token.
    """
    try:
        with db.engine.connect() as conn:
            rows = conn.execute(
                text(
                    """
                    SELECT DISTINCT account_id
                      FROM google_oauth_tokens
                     WHERE LOWER(product) IN ('gbp','gmb','mybusiness')
                       AND refresh_token IS NOT NULL
                     ORDER BY account_id ASC
                     LIMIT :lim
                    """
                ),
                {"lim": max_candidates},
            ).fetchall()
        return [int(r[0]) for r in rows]
    except Exception:
        # On error, return empty list; caller logs higher up
        return []


def _last_gmb_insights_time(aid: int) -> Optional[datetime]:
    """Return the most recent generated_at for this account (or None)."""
    try:
        with db.engine.connect() as conn:
            row = conn.execute(
                text(
                    """
                    SELECT MAX(generated_at)
                      FROM gmb_insights
                     WHERE account_id = :aid
                    """
                ),
                {"aid": aid},
            ).fetchone()
        return row[0] if row and row[0] else None
    except Exception:
        return None


def _generate_gmb_insights_for_account(app, aid: int) -> bool:
    """
    Pull GBP performance and create insights via OpenAI.
    Uses helper functions from app.gmb to avoid duplication.
    """
    try:
        # Lazy import to avoid circular imports at module import time
        from app.gmb import (
            _refresh_token as gmb_refresh_token,
            _gbp_list_first_location_name,
            _gbp_fetch_performance,
            _gbp_metrics_to_prompt,
            _openai_insights_from_metrics,
            _save_insights,
        )
    except Exception:
        app.logger.exception("[CRON] could not import GMB helpers")
        return False

    # 1) Refresh access token
    access_token = gmb_refresh_token(aid)
    if not access_token:
        app.logger.info("[CRON] skip account_id=%s (no access token)", aid)
        return False

    # 2) Find first location
    loc = _gbp_list_first_location_name(access_token)
    if not loc:
        app.logger.info("[CRON] skip account_id=%s (no GBP locations)", aid)
        return False

    # 3) Fetch 28-day performance
    metrics = _gbp_fetch_performance(access_token, loc, days=28)

    # 4) Build LLM prompt & get HTML insights
    summary = _gbp_metrics_to_prompt(metrics)
    html = _openai_insights_from_metrics(summary)

    # 5) Persist insights
    _save_insights(aid, html)
    app.logger.info("[CRON] insights saved for account_id=%s", aid)
    return True


# =========================
# AI Agents (Daily)
# =========================

def _run_daily_ai_agents(app) -> None:
    """
    Run AI agents for all Google Ads-connected accounts.
    Agents analyse account data and make optimisation decisions automatically.
    """
    enabled = app.config.get("AI_AGENTS_ENABLED", True)
    if not enabled:
        app.logger.info("[CRON] AI agents disabled (AI_AGENTS_ENABLED=False)")
        return

    from app.tasks.agent_scheduler import run_agents_for_all_accounts
    with app.app_context():
        success, errors = run_agents_for_all_accounts(layer='all')
        app.logger.info(
            "[CRON] AI agents completed: %d succeeded, %d failed", success, errors
        )


# =========================
# Google Ads Optimizations Analysis
# =========================

def _run_daily_google_ads_optimizations(app) -> None:
    """
    Generate Google Ads optimization analysis for eligible accounts and send email notifications.
    - Only runs for accounts that have a Google Ads connection.
    - Per-account interval: configurable via GOOGLE_ADS_ANALYSIS_INTERVAL_DAYS (default 7 days).
    - Per-run cap: GOOGLE_ADS_ANALYSIS_MAX_PER_RUN (default 25).
    """
    # Feature flag
    enabled = app.config.get("GOOGLE_ADS_ANALYSIS_ENABLED", True)
    if not enabled:
        app.logger.info("[CRON] Google Ads optimization analysis disabled (GOOGLE_ADS_ANALYSIS_ENABLED=False)")
        return

    max_per_run = int(app.config.get("GOOGLE_ADS_ANALYSIS_MAX_PER_RUN", 25))
    lookback_days = int(app.config.get("GOOGLE_ADS_ANALYSIS_INTERVAL_DAYS", 7))  # Weekly by default
    cutoff = datetime.utcnow() - timedelta(days=lookback_days)

    # Find accounts with Google Ads tokens
    accounts = _accounts_with_google_ads_tokens(max_candidates=200)
    if not accounts:
        app.logger.info("[CRON] No Google Ads-connected accounts to consider")
        return

    app.logger.info(
        "[CRON] Considering %d Google Ads-connected accounts for optimization analysis (interval >= %d days, cap=%d)",
        len(accounts), lookback_days, max_per_run
    )

    processed = 0
    for aid in accounts:
        if processed >= max_per_run:
            break
        try:
            last = _last_google_ads_analysis_time(aid)
            if last and last > cutoff:
                # Too recent; skip
                continue

            ok = _generate_google_ads_optimizations_for_account(app, aid)
            if ok:
                processed += 1
        except Exception:
            app.logger.exception("[CRON] Google Ads optimization analysis failed for account_id=%s", aid)

    app.logger.info("[CRON] Google Ads optimization analysis completed for %d account(s)", processed)


def _accounts_with_google_ads_tokens(max_candidates: int = 200) -> List[int]:
    """
    Return a list of account_ids that have a Google Ads refresh token.
    """
    try:
        with db.engine.connect() as conn:
            rows = conn.execute(
                text(
                    """
                    SELECT DISTINCT account_id
                      FROM google_oauth_tokens
                     WHERE LOWER(product) IN ('ads', 'adwords', 'google_ads')
                       AND refresh_token IS NOT NULL
                     ORDER BY account_id ASC
                     LIMIT :lim
                    """
                ),
                {"lim": max_candidates},
            ).fetchall()
        return [int(r[0]) for r in rows]
    except Exception:
        # On error, return empty list; caller logs higher up
        return []


def _last_google_ads_analysis_time(aid: int) -> Optional[datetime]:
    """Return the most recent optimization run time for this account, or None if never run."""
    try:
        with db.engine.connect() as conn:
            row = conn.execute(
                text(
                    "SELECT ran_at FROM google_ads_optimization_runs"
                    " WHERE account_id = :aid"
                    " ORDER BY ran_at DESC LIMIT 1"
                ),
                {"aid": aid},
            ).fetchone()
        return row[0] if row else None
    except Exception:
        return None


def _record_google_ads_analysis_time(aid: int) -> None:
    """Upsert the latest optimization run timestamp for this account."""
    try:
        with db.engine.connect() as conn:
            conn.execute(
                text(
                    "INSERT INTO google_ads_optimization_runs (account_id, ran_at)"
                    " VALUES (:aid, NOW())"
                    " ON DUPLICATE KEY UPDATE ran_at = NOW()"
                ),
                {"aid": aid},
            )
            conn.commit()
    except Exception:
        pass


def _generate_google_ads_optimizations_for_account(app, aid: int) -> bool:
    """
    Generate Google Ads optimization analysis and send email notification.
    """
    try:
        # Lazy imports to avoid circular dependencies
        from app.models import User, Account
        from app.services.email_service import send_google_ads_optimizations_email

        # Import analysis function from google blueprint
        # We'll use the existing _analyze_ads_opportunities and _get_ads_state functions
        from app.google import _analyze_ads_opportunities, _get_ads_state

    except Exception:
        app.logger.exception("[CRON] could not import Google Ads helpers")
        return False

    # 1) Get account and primary user
    account = Account.query.get(aid)
    if not account:
        app.logger.info("[CRON] skip account_id=%s (account not found)", aid)
        return False

    # Get primary user for this account (account owner or first team member)
    user = User.query.filter_by(id=account.user_id).first() if hasattr(account, 'user_id') else None
    if not user:
        # Fallback: get first user associated with this account through team membership
        from app.models import TeamMember
        team_member = TeamMember.query.filter_by(account_id=aid).first()
        if team_member:
            user = User.query.get(team_member.user_id)

    if not user:
        app.logger.info("[CRON] skip account_id=%s (no user found)", aid)
        return False

    # 2) Get Google Ads data
    try:
        ads_data = _get_ads_state(aid)
        if not ads_data or not ads_data.get('campaigns'):
            app.logger.info("[CRON] skip account_id=%s (no Google Ads data)", aid)
            return False
    except Exception as e:
        app.logger.warning("[CRON] skip account_id=%s (error getting ads data: %s)", aid, e)
        return False

    # 3) Generate analysis
    try:
        analysis = _analyze_ads_opportunities(aid, ads_data)
        if not analysis or not analysis.get('opportunities'):
            app.logger.info("[CRON] skip account_id=%s (no optimizations found)", aid)
            return False
    except Exception as e:
        app.logger.warning("[CRON] skip account_id=%s (error analyzing: %s)", aid, e)
        return False

    # 4) Calculate total monthly value
    total_savings = sum(opp.get('monthly_savings', 0) for opp in analysis['opportunities'])
    total_leads = sum(opp.get('monthly_leads', 0) for opp in analysis['opportunities'])
    total_lead_value = total_leads * 500  # $500 per lead
    total_monthly_value = total_savings + total_lead_value

    # 5) Generate opportunities URL
    base_url = app.config.get("BASE_URL", "https://grittie.io")
    opportunities_url = f"{base_url}/account/google/ads/opportunities"

    # 6) Send email notification
    try:
        email_sent = send_google_ads_optimizations_email(
            user=user,
            account=account,
            optimization_count=len(analysis['opportunities']),
            total_monthly_value=total_monthly_value,
            opportunities_url=opportunities_url
        )

        if email_sent:
            app.logger.info(
                "[CRON] Google Ads optimization email sent to %s for account %s (%d optimizations, $%,.0f/mo)",
                user.email, account.name, len(analysis['opportunities']), total_monthly_value
            )
            _record_google_ads_analysis_time(aid)
            return True
        else:
            app.logger.warning("[CRON] Failed to send email to %s for account_id=%s", user.email, aid)
            return False

    except Exception as e:
        app.logger.exception("[CRON] Error sending optimization email for account_id=%s: %s", aid, e)
        return False


# =========================
# Google Ads Advanced Intelligence
# =========================

def _run_daily_google_ads_intelligence(app) -> None:
    """
    Run Google Ads advanced intelligence features daily.
    - Negative keyword mining
    - Anomaly detection
    - Self-healing campaigns
    - Budget reallocation
    - Seasonal forecasting
    """
    enabled = app.config.get("GOOGLE_ADS_INTELLIGENCE_ENABLED", True)
    if not enabled:
        app.logger.info("[CRON] Google Ads intelligence disabled")
        return

    # Get list of active Google Ads accounts
    accounts = _accounts_with_google_ads_tokens(max_candidates=100)
    if not accounts:
        app.logger.info("[CRON] No Google Ads accounts to process")
        return

    app.logger.info(f"[CRON] Processing {len(accounts)} Google Ads accounts for intelligence features")

    for account_id in accounts:
        try:
            from app.services.action_generator import _log as _log_decision

            # 1. Negative keyword auto-executor — routes by confidence:
            #    high-confidence → executes + logs; low-confidence → queues for approval
            try:
                from app.services.google_ads_auto_executor import GoogleAdsAutoExecutor
                executor = GoogleAdsAutoExecutor(account_id)
                neg_actions = executor.auto_add_negative_keywords(lookback_days=30, dry_run=False)
                if neg_actions:
                    app.logger.info(f"[CRON] Account {account_id}: Auto-executor processed {len(neg_actions)} negative keyword actions")
            except Exception as ex:
                app.logger.warning(f"[CRON] Account {account_id}: auto_add_negative_keywords failed: {ex}")

            # 2. Detect anomalies
            from app.services.google_ads_forecasting import detect_anomalies
            anomalies = detect_anomalies(account_id, lookback_days=7)
            if anomalies:
                app.logger.info(f"[CRON] Account {account_id}: Detected {len(anomalies)} anomalies")

            # 3. Self-healing campaigns — generate recommendations and queue for approval
            from app.services.google_ads_automation import run_self_healing_campaigns
            result = run_self_healing_campaigns(account_id, dry_run=True)
            for rec in result.get('recommendations', []):
                try:
                    _log_decision({
                        "account_id":    account_id,
                        "decision_type": rec.get("action_type", "campaign_change"),
                        "title":         f"Auto: {rec.get('action_type','change').replace('_',' ').title()} — {rec.get('entity_name','')}"[:120],
                        "description":   rec.get("reason", ""),
                        "reasoning":     f"Self-healing rule triggered. Metrics: {rec.get('trigger_metrics', {})}",
                        "risk_level":    "medium",
                        "requires_approval": True,
                        "confidence":    0.80,
                        "campaign_id":   rec.get("campaign_id"),
                        "ad_group_id":   rec.get("ad_group_id"),
                        "customer_id":   None,
                        "action_data":   str(rec),
                        "expected_monthly_savings": None,
                        "expected_monthly_leads":   None,
                        "expected_improvement_pct": None,
                    })
                except Exception:
                    pass
            if result.get('total_changes', 0) > 0:
                app.logger.info(f"[CRON] Account {account_id}: Self-healing queued {result['total_changes']} recommendations")

            # 4. Budget reallocation — queue recommendations for approval
            from app.services.google_ads_automation import reallocate_budgets
            realloc = reallocate_budgets(account_id, dry_run=True)
            for r in realloc.get('reallocations', []):
                try:
                    savings = r.get("estimated_savings") or r.get("expected_savings")
                    _log_decision({
                        "account_id":    account_id,
                        "decision_type": "budget_reallocation",
                        "title":         f"Budget: Reallocate to {r.get('campaign_name','campaign')}"[:120],
                        "description":   r.get("reason", ""),
                        "reasoning":     f"Budget reallocation analysis. Change: {r.get('change_amount')}",
                        "risk_level":    "low",
                        "requires_approval": True,
                        "confidence":    0.85,
                        "campaign_id":   r.get("campaign_id"),
                        "ad_group_id":   None,
                        "customer_id":   None,
                        "action_data":   str(r),
                        "expected_monthly_savings": float(savings) if savings else None,
                        "expected_monthly_leads":   None,
                        "expected_improvement_pct": None,
                    })
                except Exception:
                    pass
            if realloc.get('reallocations'):
                app.logger.info(f"[CRON] Account {account_id}: Budget reallocation queued {len(realloc['reallocations'])} recommendations")

            # 5. Seasonal forecasting (weekly)
            if datetime.utcnow().weekday() == 0:  # Monday only
                from app.services.google_ads_forecasting import forecast_seasonal_demand
                for category in ['HVAC', 'Plumbing', 'Roofing', 'Lawn Care']:
                    forecasts = forecast_seasonal_demand(account_id, category, forecast_days=90)
                    if forecasts:
                        app.logger.info(f"[CRON] Account {account_id}: Generated {len(forecasts)} days of {category} forecasts")

        except Exception as e:
            app.logger.exception(f"[CRON] Error processing intelligence for account {account_id}: {e}")

    app.logger.info("[CRON] Google Ads intelligence processing completed")


def _run_monthly_google_ads_performance_emails(app) -> None:
    """
    Send monthly performance report emails to users with Google Ads accounts.
    Runs on the 1st day of each month.
    """
    # Only run on the 1st of the month
    now = datetime.utcnow()
    if now.day != 1:
        app.logger.debug(f"[CRON] Skipping monthly Google Ads emails (not 1st of month, today is {now.day})")
        return

    enabled = app.config.get("GOOGLE_ADS_MONTHLY_EMAILS_ENABLED", True)
    if not enabled:
        app.logger.info("[CRON] Google Ads monthly emails disabled")
        return

    # Get list of active Google Ads accounts
    accounts = _accounts_with_google_ads_tokens(max_candidates=100)
    if not accounts:
        app.logger.info("[CRON] No Google Ads accounts to send monthly emails to")
        return

    app.logger.info(f"[CRON] Sending monthly performance emails to {len(accounts)} Google Ads accounts")

    from flask import render_template
    from app.services.email_service import send_email
    from app.models import Account

    emails_sent = 0
    errors = 0

    for account_id in accounts:
        try:
            # Get account and user email
            account = Account.query.get(account_id)
            if not account or not account.user:
                app.logger.warning(f"[CRON] Account {account_id} or user not found")
                continue

            user_email = account.user.email
            if not user_email:
                app.logger.warning(f"[CRON] Account {account_id} has no email address")
                continue

            # Get ads data and analysis
            from app.google import _get_ads_state, _analyze_ads_opportunities
            ads_data = _get_ads_state(account_id)
            analysis = _analyze_ads_opportunities(account_id, ads_data)

            # Generate email content
            email_html = render_template(
                'google/emails/monthly_performance.html',
                analysis=analysis,
                account_name=account.name or "Your Account",
                now=now
            )

            # Send email
            success = send_email(
                to=user_email,
                subject=f"📊 Google Ads Monthly Performance Report - {analysis.get('grade', 'N/A')} Grade",
                html_body=email_html,
                from_name="Grittie Google Ads AI"
            )

            if success:
                emails_sent += 1
                app.logger.info(f"[CRON] Monthly report sent to {user_email} for account {account_id}")
            else:
                errors += 1
                app.logger.error(f"[CRON] Failed to send monthly report to {user_email} for account {account_id}")

        except Exception as e:
            errors += 1
            app.logger.exception(f"[CRON] Error sending monthly report for account {account_id}: {e}")

    app.logger.info(f"[CRON] Monthly Google Ads emails completed: {emails_sent} sent, {errors} errors")


# =========================
# Safety Layer Checks
# =========================

def _run_daily_safety_checks(app) -> None:
    """
    Run rollback detection for all accounts that have autonomous mode enabled.
    Flags any ai_actions where CPL worsened >30% after execution.
    Anomaly detection runs inline per-cycle in base.py; this covers rollbacks.
    """
    with app.app_context():
        try:
            from sqlalchemy import text
            from app import db

            # Find accounts that have autonomous agents active
            accounts_sql = text("""
                SELECT DISTINCT a.id AS account_id
                FROM accounts a
                JOIN google_oauth_tokens g ON g.account_id = a.id
                WHERE a.status = 'active'
                  AND g.credentials_json IS NOT NULL
                  AND a.google_ads_customer_id IS NOT NULL
            """)
            with db.engine.connect() as conn:
                accounts = conn.execute(accounts_sql).fetchall()

        except Exception:
            app.logger.exception("[CRON] Safety layer: failed to load accounts")
            return

        from app.services.safety_layer import run_all_safety_checks_for_account

        total_flags = 0
        for row in accounts:
            try:
                result = run_all_safety_checks_for_account(row.account_id)
                flags = len(result.get("rollback_flags", []))
                total_flags += flags
                if flags or result.get("anomaly"):
                    app.logger.info(
                        "[CRON] Safety account=%d anomaly=%s rollback_flags=%d detail=%s",
                        row.account_id,
                        result.get("anomaly"),
                        flags,
                        result.get("anomaly_detail", ""),
                    )
            except Exception:
                app.logger.exception(
                    "[CRON] Safety layer failed for account %d", row.account_id
                )

        app.logger.info("[CRON] Safety checks complete — %d rollback flags raised", total_flags)


# =========================
# Lead Generation Automation
# =========================

def _run_daily_lead_automation(app) -> None:
    """
    Run automated lead generation and outreach.

    This systematically:
    - Creates campaigns for cities and service categories
    - Scrapes leads from Google (respects daily limits)
    - Enriches leads with decision maker info
    - Sends automated emails (skips Sundays)
    - Resumes from where it stopped previously
    """
    enabled = app.config.get("LEAD_AUTOMATION_ENABLED", True)
    if not enabled:
        app.logger.info("[CRON] Lead automation disabled")
        return

    try:
        from app.services.lead_automation_service import LeadAutomationService

        service = LeadAutomationService()
        result = service.run_daily_automation()

        app.logger.info(
            "[CRON] Lead automation completed: %d campaigns scraped, %d leads enriched, %d emails sent",
            result['scraped'], result['enriched'], result['sent']
        )

    except Exception as e:
        app.logger.exception(f"[CRON] Error running lead automation: {e}")


def _keyword_variations(industry: str) -> list:
    """Return search query variations for an industry to multiply scrape coverage."""
    base = industry.strip().lower()
    # Normalize common abbreviations
    synonyms = {
        'hvac': ['HVAC contractor', 'air conditioning repair', 'heating repair', 'AC company', 'furnace repair'],
        'plumbing': ['plumber', 'plumbing contractor', 'plumbing repair', 'drain cleaning', 'plumbing company'],
        'roofing': ['roofer', 'roofing contractor', 'roof repair', 'roofing company', 'roof replacement'],
        'electrical': ['electrician', 'electrical contractor', 'electrical repair', 'electrical company'],
        'landscaping': ['landscaper', 'lawn care', 'landscaping company', 'lawn service', 'yard maintenance'],
        'painting': ['painter', 'painting contractor', 'house painter', 'painting company', 'exterior painting'],
        'cleaning': ['cleaning service', 'house cleaning', 'maid service', 'commercial cleaning', 'janitorial'],
        'pest control': ['exterminator', 'pest control company', 'bug exterminator', 'termite control'],
        'flooring': ['flooring contractor', 'hardwood floors', 'flooring company', 'carpet installation'],
        'remodeling': ['remodeling contractor', 'home renovation', 'kitchen remodel', 'bathroom remodel'],
        'moving': ['moving company', 'movers', 'local movers', 'moving service'],
        'tree service': ['tree trimming', 'tree removal', 'arborist', 'tree cutting'],
        'garage door': ['garage door repair', 'garage door company', 'garage door installation'],
        'windows': ['window replacement', 'window company', 'window installation', 'window contractor'],
        'locksmith': ['locksmith service', '24 hour locksmith', 'emergency locksmith'],
    }
    for key, variants in synonyms.items():
        if key in base:
            return variants[:4]  # Use up to 4 variants = 4× coverage per campaign
    # Generic fallback: contractor, company, service, repair
    return [base, f'{base} contractor', f'{base} company', f'{base} service']


def _run_daily_lead_crawl(app) -> None:
    """Scrape Google/Maps for new leads — targets 200–500 new companies per day."""
    from app.models_leads import LeadCampaign
    from app.services.serpapi_scraper import SerpAPIScraperService, SerpAPIQuotaExhaustedError
    from sqlalchemy import text as sa_text

    # Campaigns with a real location AND/OR industry (skip pure 'all' campaigns)
    campaigns = LeadCampaign.query.filter(
        db.or_(
            db.and_(
                LeadCampaign.location.isnot(None),
                LeadCampaign.location != '',
                LeadCampaign.location != 'all'
            ),
            db.and_(
                LeadCampaign.industry_service.isnot(None),
                LeadCampaign.industry_service != '',
                LeadCampaign.industry_service != 'all'
            )
        )
    ).order_by(LeadCampaign.last_automation_run.asc().nullsfirst()).limit(10).all()

    if not campaigns:
        app.logger.info("[CRON] Lead crawl: no scrapable campaigns (all are 'all' audience)")
        return

    try:
        scraper = SerpAPIScraperService()
    except Exception as e:
        app.logger.warning("[CRON] Lead crawl: SerpAPI not configured (%s)", e)
        return

    total_new = 0
    # ~200 companies/day: each search returns ~10 maps + 5 organic = ~15 results
    # 15 searches × 15 results = 225 companies — 20 searches for buffer
    DAILY_SEARCH_BUDGET = 20

    searches_done = 0
    for campaign in campaigns:
        if searches_done >= DAILY_SEARCH_BUDGET:
            break

        industry = campaign.industry_service or ''
        location = campaign.location or ''
        if not industry or not location:
            continue

        # Use keyword variations to multiply coverage: "HVAC" → 4 different queries
        keywords = _keyword_variations(industry)
        # Budget per campaign split across keywords, at least 1 page each
        pages_per_keyword = max(1, (DAILY_SEARCH_BUDGET // max(len(campaigns), 1)) // max(len(keywords), 1))

        # Use keyword variations to multiply coverage: "HVAC" → 4 different queries
        keywords = _keyword_variations(industry)
        pages_per_keyword = max(1, (DAILY_SEARCH_BUDGET // max(len(campaigns), 1)) // max(len(keywords), 1))

        done_crawl = False
        for keyword in keywords:
            if done_crawl:
                break
            for page_num in range(pages_per_keyword):
                if searches_done >= DAILY_SEARCH_BUDGET:
                    done_crawl = True
                    break
                start_offset = page_num * 10
                query = f"{keyword} {location}" if location.lower() not in keyword.lower() else keyword
                try:
                    results = scraper.scrape_campaign(
                        query=query,
                        location=location,
                        scrape_ads=True,
                        scrape_maps=True,
                        scrape_lsa=True,
                        scrape_organic=True,
                        max_organic=10,
                        start=start_offset,
                    )
                    searches_done += 1

                    new_this_search = 0
                    for source_type, items in results.items():
                        for item in items:
                            website = item.get('website', '')
                            name = item.get('title', '') or item.get('name', '')
                            if not name:
                                continue
                            domain = website.replace('https://', '').replace('http://', '').split('/')[0] if website else ''
                            if domain:
                                exists = db.session.execute(
                                    sa_text("SELECT 1 FROM leads WHERE website LIKE :d LIMIT 1"),
                                    {'d': f'%{domain}%'}
                                ).fetchone()
                                if exists:
                                    continue
                            db.session.execute(sa_text("""
                                INSERT IGNORE INTO leads
                                    (campaign_id, company_name, website, source, lead_status, enrichment_status, created_at)
                                VALUES
                                    (:cid, :name, :website, :src, 'new', 'pending', NOW())
                            """), {'cid': campaign.id, 'name': name[:255], 'website': website[:500] if website else '', 'src': source_type})
                            new_this_search += 1

                    db.session.execute(
                        sa_text("UPDATE lead_campaigns SET last_automation_run = NOW() WHERE id = :id"),
                        {'id': campaign.id}
                    )
                    db.session.commit()
                    total_new += new_this_search
                    app.logger.info("[CRON] Lead crawl: campaign %d q=%r page %d +%d leads",
                                    campaign.id, query, page_num + 1, new_this_search)

                except SerpAPIQuotaExhaustedError:
                    app.logger.warning("[CRON] Lead crawl: SerpAPI quota exhausted — stopping")
                    done_crawl = True
                    break
                except Exception:
                    app.logger.exception("[CRON] Lead crawl: campaign %d q=%r page %d failed",
                                         campaign.id, query, page_num)

    app.logger.info("[CRON] Lead crawl: done — %d new leads from %d searches", total_new, searches_done)


def _run_daily_lead_enrich(app) -> None:
    """Enrich all leads that don't yet have a decision-maker email."""
    try:
        from app.services.lead_automation_service import LeadAutomationService
        service = LeadAutomationService()
        result = service.run_enrichment()
        app.logger.info("[CRON] Lead enrich: %d leads enriched", result.get('enriched', 0))
    except Exception:
        app.logger.exception("[CRON] Lead enrich failed")


def _run_daily_email_blast(app) -> None:
    """Call the send_daily logic from cron context (weekdays only)."""
    from sqlalchemy import text as sa_text
    from app.models_leads import LeadContact, EmailSequence, LeadContactEmail, EmailUnsubscribe, Lead
    from app.models import CompanyContact
    from app.services.brevo_outreach import BrevoOutreachService

    daily_limit = 250
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)

    sent_today = (
        LeadContactEmail.query.filter(LeadContactEmail.created_at >= today_start).count()
    )
    if sent_today >= daily_limit:
        app.logger.info("[CRON] Email blast daily limit already reached (%d)", sent_today)
        return

    remaining = daily_limit - sent_today
    brevo = BrevoOutreachService()
    sent_count = 0
    skipped_count = 0

    id_rows = db.session.execute(sa_text("""
        SELECT lc.id FROM lead_contacts lc
        INNER JOIN company_contacts cc ON lc.company_contact_id = cc.id
        WHERE cc.email IS NOT NULL AND cc.email != ''
          AND lc.email_status IN ('pending', 'sent')
        ORDER BY ISNULL(lc.last_email_sent_at) DESC, lc.last_email_sent_at ASC
        LIMIT :lim
    """), {'lim': remaining + 50}).fetchall()
    contact_ids = [r[0] for r in id_rows]

    sendable = LeadContact.query.filter(LeadContact.id.in_(contact_ids)).all() if contact_ids else []

    for lc in sendable:
        if remaining <= 0:
            break

        cc = CompanyContact.query.get(lc.company_contact_id)
        if not cc or not cc.email:
            continue

        email = cc.email.strip()
        if EmailUnsubscribe.query.filter(
            db.func.lower(EmailUnsubscribe.email) == email.lower()
        ).first():
            lc.email_status = 'unsubscribed'
            db.session.commit()
            continue

        lead = lc.lead
        if not lead or not lead.campaign:
            skipped_count += 1
            continue

        campaign = lead.campaign
        sequences = (
            EmailSequence.query.filter_by(campaign_id=campaign.id, is_active=True)
            .order_by(EmailSequence.step_number).all()
        )
        if not sequences:
            sequences = (
                EmailSequence.query.filter_by(campaign_id=None, is_active=True)
                .order_by(EmailSequence.step_number).all()
            )
        if not sequences:
            skipped_count += 1
            continue

        sent_steps = {
            r.sequence_step for r in
            LeadContactEmail.query.filter_by(contact_id=lc.id)
            .with_entities(LeadContactEmail.sequence_step).all()
        }
        next_seq = next((s for s in sequences if s.step_number not in sent_steps), None)
        if next_seq is None:
            lc.email_status = 'sent'
            db.session.commit()
            skipped_count += 1
            continue

        if sent_steps and lc.last_email_sent_at:
            days_since = (datetime.utcnow() - lc.last_email_sent_at).days
            if days_since < next_seq.delay_days:
                skipped_count += 1
                continue

        name = cc.full_name or lc.name or lead.decision_maker_name or 'there'
        title = cc.title or lc.title or lead.decision_maker_title or ''
        variables = {
            'company_name': lead.company_name,
            'decision_maker_name': name,
            'decision_maker_title': title,
            'service_type': campaign.industry_service,
            'location': campaign.location,
        }
        subject = brevo.personalize_template(next_seq.subject, variables)
        body_html = brevo.personalize_template(next_seq.body_html, variables)

        result = brevo.send_email(
            to_email=email, subject=subject, body_html=body_html,
            tags=[f'campaign-{campaign.id}', f'step-{next_seq.step_number}', 'cron-send'],
            custom_vars={'lead_contact_id': lc.id, 'company_contact_id': cc.id, 'sequence_id': next_seq.id}
        )

        if result.get('success'):
            db.session.add(LeadContactEmail(
                contact_id=lc.id, lead_id=lead.id, campaign_id=campaign.id,
                sequence_step=next_seq.step_number, subject=subject, body=body_html,
                to_email=email, email_provider='brevo',
                brevo_message_id=result.get('message_id'), status='sent', sent_at=datetime.utcnow()
            ))
            lc.current_sequence_step = next_seq.step_number
            lc.last_email_sent_at = datetime.utcnow()
            if lc.email_status == 'pending':
                lc.email_status = 'sent'
            if lead.email_status == 'pending':
                lead.email_status = 'sent'
                lead.last_email_sent_at = datetime.utcnow()
            db.session.commit()
            sent_count += 1
            remaining -= 1

    app.logger.info("[CRON] Email blast: sent=%d skipped=%d", sent_count, skipped_count)


def _send_to_all_unsent_ever(app):
    """
    DEPRECATED: Use _send_next_sequence_steps instead.

    This function is kept for backwards compatibility but now calls the smart sequencing system.
    """
    return _send_next_sequence_steps(app)


def _send_next_sequence_steps(app):
    """
    Smart delay-based email sequencing system.

    For each contact, this:
    1. Finds which sequence steps they've already received
    2. Determines the next step in their campaign's sequence
    3. Checks if enough delay_days have passed since last email
    4. Sends the next step if eligible

    This automatically progresses contacts through multi-step sequences
    (e.g., step 1 → wait 3 days → step 2 → wait 5 days → step 3, etc.)

    Respects:
    - Daily email limit (250 emails/day)
    - Unsubscribe list (CAN-SPAM compliance)
    - Sequence delay_days (configured per step)
    """
    enabled = app.config.get("LEAD_AUTOMATION_ENABLED", True)
    if not enabled:
        app.logger.info("[CRON] Lead automation disabled - skipping smart sequence progression")
        return

    try:
        from app.services.lead_automation_service import LeadAutomationService

        service = LeadAutomationService()
        result = service.send_next_sequence_steps()

        app.logger.info(
            "[CRON] Smart sequence progression completed: %d emails sent "
            "(%d total contacts, %d unsubscribed, %d not ready, %d completed all steps)",
            result['sent'], result.get('total_contacts_checked', 0),
            result.get('skipped_unsubscribed', 0), result.get('skipped_not_ready', 0),
            result.get('skipped_complete', 0)
        )

    except Exception as e:
        app.logger.exception(f"[CRON] Error running smart sequence progression: {e}")


# =========================
# ML Model Training (Weekly)
# =========================

def _run_weekly_performance_memory(app) -> None:
    """
    Recompute seasonal and geo performance patterns for all active Google Ads accounts.
    Runs weekly (Sunday) so agents always have up-to-date multipliers.
    """
    from datetime import datetime as _dt
    if _dt.utcnow().weekday() != 6:   # 6 = Sunday
        return

    with app.app_context():
        try:
            from sqlalchemy import text as _text
            from app import db as _db
            sql = _text("""
                SELECT DISTINCT a.id AS account_id
                FROM accounts a
                JOIN google_oauth_tokens g ON g.account_id = a.id
                WHERE a.status = 'active'
                  AND a.google_ads_customer_id IS NOT NULL
            """)
            with _db.engine.connect() as conn:
                accounts = conn.execute(sql).fetchall()
        except Exception:
            app.logger.exception("[CRON] Performance memory: failed to load accounts")
            return

        from app.services.performance_memory import update_all_memory
        ok = 0
        for row in accounts:
            try:
                result = update_all_memory(row.account_id)
                app.logger.info(
                    "[CRON] Performance memory updated: account=%d seasonal=%s geo=%s",
                    row.account_id,
                    result.get("seasonal", {}).get("months_stored", 0),
                    result.get("geo", {}).get("geo_entries", 0),
                )
                ok += 1
            except Exception:
                app.logger.exception(
                    "[CRON] Performance memory failed for account %d", row.account_id
                )
        app.logger.info("[CRON] Performance memory complete — %d/%d accounts updated", ok, len(accounts))


def _run_weekly_ml_training(app) -> None:
    """
    Retrain ML models for Google Ads optimization weekly.

    This runs every Sunday to update models with the latest data.
    Models trained:
    - BudgetROI: Predicts ROAS per campaign
    - AnomalyDetector: Detects performance anomalies
    - SpendForecast: Forecasts daily spend
    - QualityScore: Predicts quality score components
    - CPAPredictor: Predicts CPA per keyword
    - WasteClassifier: Classifies wasteful search terms
    - CTRPredictor: Predicts CTR for ad copy
    """
    # Only run on Sundays
    if datetime.utcnow().weekday() != 6:
        app.logger.debug("[CRON] Skipping ML training (not Sunday)")
        return

    enabled = app.config.get("ML_TRAINING_ENABLED", True)
    if not enabled:
        app.logger.info("[CRON] ML training disabled (ML_TRAINING_ENABLED=False)")
        return

    app.logger.info("[CRON] Starting weekly ML model training")

    try:
        from app.ml.trainer import train_all_accounts

        results = train_all_accounts()

        app.logger.info(
            "[CRON] ML training completed: %d accounts processed, %d models trained, %d errors",
            results['accounts_processed'],
            results['models_trained'],
            results['errors']
        )

    except ImportError as e:
        app.logger.warning("[CRON] ML training skipped (ml module not available): %s", e)
    except Exception as e:
        app.logger.exception(f"[CRON] Error during ML training: {e}")


def _run_weekly_ai_actions_digest(app):
    """
    Send a weekly AI Actions digest email to accounts that had AI activity.
    Runs every Monday (day-of-week == 0).
    """
    if datetime.utcnow().weekday() != 0:  # 0 = Monday
        return

    app.logger.info("[CRON] Starting weekly AI actions digest")

    with app.app_context():
        try:
            from app.models_ai_actions import AIAction
            from app.models import Account, User
            from app.emailer import send_email
            from sqlalchemy import func

            cutoff = datetime.utcnow() - timedelta(days=7)

            # Find accounts with AI activity in the last week
            rows = (
                db.session.query(
                    AIAction.account_id,
                    func.count(AIAction.id).label("total"),
                    func.sum(
                        db.case((AIAction.status == "executed", 1), else_=0)
                    ).label("executed"),
                    func.sum(
                        db.case((AIAction.status == "pending", 1), else_=0)
                    ).label("pending"),
                )
                .filter(AIAction.created_at >= cutoff)
                .group_by(AIAction.account_id)
                .all()
            )

            sent = 0
            for row in rows:
                if not row.total:
                    continue
                try:
                    account = Account.query.get(row.account_id)
                    if not account:
                        continue
                    user = User.query.filter_by(account_id=account.id).first()
                    if not user or not user.email:
                        continue

                    subject = f"Grittie AI: {row.total} actions this week"
                    body = (
                        f"Hi {user.first_name or 'there'},\n\n"
                        f"Your Grittie AI made {row.total} change(s) to your Google Ads this week:\n"
                        f"  • {row.executed or 0} executed\n"
                        f"  • {row.pending or 0} pending review\n\n"
                        f"Log in to review, approve, or undo any changes:\n"
                        f"https://grittie.io/account/google/ads/ai-actions\n\n"
                        f"— The Grittie Team"
                    )
                    send_email(to=user.email, subject=subject, body=body)
                    sent += 1
                except Exception as e:
                    app.logger.warning(f"[CRON] AI digest email failed for account {row.account_id}: {e}")

            app.logger.info(f"[CRON] AI actions digest sent to {sent} accounts")

        except Exception as e:
            app.logger.exception(f"[CRON] AI actions digest error: {e}")


# =========================
# Weekly SMS Digest
# =========================

def _run_weekly_sms_digest(app) -> None:
    """
    Send a short weekly SMS to users who have opted in.
    Runs every Monday. Message: leads, CPL, top campaign.
    """
    if datetime.utcnow().weekday() != 0:  # Monday only
        return

    app.logger.info("[CRON] Starting weekly SMS digest")

    with app.app_context():
        try:
            from app.models import User, Account
            from app.lead_intake import _send_sms
            from sqlalchemy import text as _text

            # Pull users opted in with a verified phone
            opted_in = (
                User.query
                .filter(
                    User.sms_opt_in == True,
                    User.phone_number.isnot(None),
                )
                .all()
            )

            if not opted_in:
                app.logger.info("[CRON] No SMS opt-in users, skipping digest")
                return

            cutoff = datetime.utcnow() - timedelta(days=7)
            sent = 0
            errors = 0

            for user in opted_in:
                try:
                    account = user.account
                    if not account:
                        continue

                    # Pull weekly lead count from LeadIngest if available
                    leads_this_week = 0
                    cpl_str = "N/A"
                    top_campaign = None
                    try:
                        from app.models import LeadIngest
                        leads_this_week = LeadIngest.query.filter(
                            LeadIngest.account_id == account.id,
                            LeadIngest.created_at >= cutoff,
                        ).count()
                    except Exception:
                        pass

                    # Pull CPL from Google Ads spend / leads if available
                    try:
                        from app.models import GoogleAdsMetric
                        row = db.session.execute(
                            _text(
                                "SELECT SUM(cost_micros)/1000000.0 as spend "
                                "FROM google_ads_metrics "
                                "WHERE account_id = :aid AND date >= :cutoff"
                            ),
                            {"aid": account.id, "cutoff": cutoff.date()},
                        ).fetchone()
                        if row and row.spend and leads_this_week:
                            cpl = row.spend / leads_this_week
                            cpl_str = f"${cpl:.0f}"
                    except Exception:
                        pass

                    # Top campaign by impressions this week
                    try:
                        top_row = db.session.execute(
                            _text(
                                "SELECT campaign_name FROM google_ads_metrics "
                                "WHERE account_id = :aid AND date >= :cutoff "
                                "GROUP BY campaign_name ORDER BY SUM(impressions) DESC LIMIT 1"
                            ),
                            {"aid": account.id, "cutoff": cutoff.date()},
                        ).fetchone()
                        if top_row:
                            top_campaign = top_row[0]
                    except Exception:
                        pass

                    account_name = (account.name or "Your account").split()[0]
                    lines = [f"Grittie weekly · {account_name}"]
                    lines.append(f"Leads: {leads_this_week}  |  CPL: {cpl_str}")
                    if top_campaign:
                        lines.append(f"Top: {top_campaign[:40]}")
                    lines.append("Reply STOP to unsubscribe.")
                    message = "\n".join(lines)

                    _send_sms(user.phone_number, message)
                    sent += 1
                    app.logger.info("[CRON] SMS digest sent to user %s", user.id)

                except Exception as e:
                    errors += 1
                    app.logger.exception("[CRON] SMS digest failed for user %s: %s", user.id, e)

            app.logger.info("[CRON] Weekly SMS digest done: %d sent, %d errors", sent, errors)

        except Exception as e:
            app.logger.exception("[CRON] Weekly SMS digest top-level error: %s", e)


# =========================
# SEO AI Agents (Weekly)
# =========================

def _run_weekly_seo_ai_agents(app) -> None:
    """
    Run SEO AI agents weekly (Sundays) for all accounts with GSC connected.
    Generates content recommendations, freshness plans, and SEO roadmaps.
    Throttled to once per 7 days per account.
    """
    if datetime.utcnow().weekday() != 6:  # Sunday only
        return

    app.logger.info("[CRON] Starting weekly SEO AI agents")

    try:
        from sqlalchemy import text as _text
        with db.engine.connect() as conn:
            rows = conn.execute(_text("""
                SELECT DISTINCT account_id
                FROM google_oauth_tokens
                WHERE LOWER(product) IN ('gsc', 'search_console', 'searchconsole')
                  AND refresh_token IS NOT NULL
                ORDER BY account_id ASC
                LIMIT 100
            """)).fetchall()
        accounts = [int(r[0]) for r in rows]
    except Exception:
        app.logger.exception("[CRON] SEO AI agents: failed to load GSC accounts")
        return

    if not accounts:
        app.logger.info("[CRON] SEO AI agents: no GSC-connected accounts")
        return

    app.logger.info("[CRON] SEO AI agents: processing %d accounts", len(accounts))

    for aid in accounts:
        with app.app_context():
            try:
                from app.seo.keyword_gaps import run_keyword_gap_analysis
                from app.google import _is_connected, _get_gsc_selected_site
                from app.ai_clients import get_ai_client
                import json, re as _re

                if not _is_connected(aid, "gsc"):
                    continue

                gsc_url = _get_gsc_selected_site(aid)
                if not gsc_url:
                    continue

                gap = run_keyword_gap_analysis(aid, gsc_url)
                if gap.get("error"):
                    continue

                client = get_ai_client()

                # --- Content Recommendations ---
                missing = gap.get("missing_content", [])[:10]
                wins = gap.get("quick_wins", [])[:10]
                clusters = gap.get("clusters", [])[:8]
                gap_context = (
                    f"Missing content opportunities: {json.dumps(missing)}\n"
                    f"Quick wins (positions 4-20): {json.dumps(wins)}\n"
                    f"Keyword clusters: {json.dumps(clusters)}"
                )

                # Load prompt from DB or use default
                try:
                    from app.models_ads import AIPrompt
                    p = AIPrompt.query.filter_by(prompt_key="seo_content_recommendations", is_active=True).first()
                    tmpl = p.prompt_template if p else None
                except Exception:
                    tmpl = None

                prompt = (tmpl or (
                    "Based on this keyword gap analysis data, recommend topic clusters.\n\n"
                    "{gap_context}\n\n"
                    "Return a JSON array of 6-8 topic cluster recommendations with: "
                    "cluster_name, pillar_topic, supporting_topics (3-5 titles), "
                    "monthly_searches_potential, rationale. JSON only."
                )).replace("{gap_context}", gap_context)

                resp = client.messages.create(
                    model="claude-haiku-4-5-20251001",
                    max_tokens=1800,
                    messages=[{"role": "user", "content": prompt}],
                )
                raw = resp.content[0].text
                match = _re.search(r'\[.*\]', raw, _re.DOTALL)
                if match:
                    # Store result — save to a simple log or future SEOScanResult table
                    from app.models_seo import SEOScanResult
                    SEOScanResult.save_result(
                        account_id=aid,
                        site_id=None,
                        scan_type="content_recommendations",
                        issue_count=0,
                        item_count=len(json.loads(match.group())),
                        data={"recommendations": json.loads(match.group()), "generated_at": datetime.utcnow().isoformat()},
                    )
                    app.logger.info("[CRON] SEO content recommendations saved for account %d", aid)

            except Exception:
                app.logger.exception("[CRON] SEO AI agents failed for account %d", aid)

    app.logger.info("[CRON] Weekly SEO AI agents complete")


def _run_weekly_freshness_scan(app):
    """Weekly freshness scan — runs Sunday only. Saves staleness data to SEOScanResult."""
    if datetime.utcnow().weekday() != 6:  # Sunday only
        return

    with app.app_context():
        try:
            from app.models_wp import WPSite
            from app.models_seo import SEOScanResult
            from datetime import timedelta
            import re as _re

            sites = WPSite.query.filter(WPSite.account_id.isnot(None)).all()
            for site in sites:
                try:
                    from app.wp.wp_client import WPClient
                    c = WPClient(site.base_url, site.username, site.app_password)
                    posts = c.list_posts(per_page=100, status="publish")
                    if not posts:
                        continue

                    now = datetime.utcnow()
                    stale_posts = []
                    for p in posts:
                        modified_str = p.get("modified") or p.get("date") or ""
                        try:
                            modified = datetime.strptime(modified_str[:19], "%Y-%m-%dT%H:%M:%S")
                        except Exception:
                            continue
                        days_old = (now - modified).days
                        # Age component: 0-50
                        age_score = min(50, int(days_old / 365 * 50))
                        staleness = age_score
                        title = _re.sub(r"<[^>]+>", "", (p.get("title") or {}).get("rendered", "") or "")
                        if staleness >= 40:
                            stale_posts.append({
                                "url": p.get("link", ""),
                                "title": title,
                                "days_old": days_old,
                                "staleness": staleness,
                            })

                    stale_posts.sort(key=lambda x: x["staleness"], reverse=True)
                    SEOScanResult.save_result(
                        account_id=site.account_id,
                        site_id=site.id,
                        scan_type="freshness",
                        issue_count=len(stale_posts),
                        item_count=len(posts),
                        data={
                            "stale_count": len(stale_posts),
                            "total": len(posts),
                            "top_stale": stale_posts[:10],
                        },
                    )
                    app.logger.info(f"[CRON] freshness scan for site {site.id}: {len(stale_posts)} stale posts")
                except Exception:
                    app.logger.exception(f"[CRON] freshness scan failed for site {site.id}")
        except Exception:
            app.logger.exception("[CRON] _run_weekly_freshness_scan outer failure")


def _run_weekly_image_seo_scan(app):
    """Weekly image SEO scan — runs Sunday only. Saves alt text gaps to SEOScanResult."""
    if datetime.utcnow().weekday() != 6:  # Sunday only
        return

    with app.app_context():
        try:
            from app.models_wp import WPSite
            from app.models_seo import SEOScanResult
            import re as _re

            sites = WPSite.query.filter(WPSite.account_id.isnot(None)).all()
            for site in sites:
                try:
                    from app.wp.wp_client import WPClient
                    c = WPClient(site.base_url, site.username, site.app_password)
                    posts = c.list_posts(per_page=100, status="publish")
                    if not posts:
                        continue

                    missing_alt = []
                    total_images = 0
                    for p in posts:
                        content = (p.get("content") or {}).get("rendered", "") or ""
                        imgs = _re.findall(r'<img[^>]+>', content, _re.IGNORECASE)
                        total_images += len(imgs)
                        for img in imgs:
                            alt_m = _re.search(r'alt=["\']([^"\']*)["\']', img, _re.IGNORECASE)
                            alt = alt_m.group(1).strip() if alt_m else ""
                            if not alt:
                                title = _re.sub(r"<[^>]+>", "", (p.get("title") or {}).get("rendered", "") or "")
                                src_m = _re.search(r'src=["\']([^"\']+)["\']', img, _re.IGNORECASE)
                                missing_alt.append({
                                    "post_url": p.get("link", ""),
                                    "post_title": title,
                                    "img_src": src_m.group(1) if src_m else "",
                                })

                    SEOScanResult.save_result(
                        account_id=site.account_id,
                        site_id=site.id,
                        scan_type="image_seo",
                        issue_count=len(missing_alt),
                        item_count=total_images,
                        data={
                            "missing_alt_count": len(missing_alt),
                            "total_images": total_images,
                            "missing_alt_samples": missing_alt[:20],
                        },
                    )
                    app.logger.info(f"[CRON] image_seo scan for site {site.id}: {len(missing_alt)}/{total_images} missing alt")
                except Exception:
                    app.logger.exception(f"[CRON] image_seo scan failed for site {site.id}")
        except Exception:
            app.logger.exception("[CRON] _run_weekly_image_seo_scan outer failure")


def _run_daily_content_queue(app):
    """
    Daily: read the latest content_recommendations for every autopilot-enabled WP site
    and queue ai_generate jobs up to each site's autopilot_daily_new limit.

    Deduplication: skips any topic title that already has a queued or done WPJob
    with a matching primary_keyword in its payload (prevents re-queueing the same post).
    """
    with app.app_context():
        try:
            from app.models_wp import WPSite, WPJob
            from app.models_seo import SEOScanResult
            from app import db

            sites = (
                WPSite.query
                .filter(WPSite.account_id.isnot(None), WPSite.autopilot_enabled == True)
                .all()
            )
            if not sites:
                app.logger.info("[CRON] content_queue: no autopilot-enabled sites")
                return

            for site in sites:
                try:
                    daily_limit = max(1, site.autopilot_daily_new or 1)
                    needs_approval = bool(site.autopilot_require_approval)

                    # Load the latest content_recommendations for this account
                    rec_row = SEOScanResult.latest(
                        site.account_id, "content_recommendations"
                    )
                    if not rec_row or not rec_row.data:
                        app.logger.info(
                            "[CRON] content_queue: no recommendations for account %d", site.account_id
                        )
                        continue

                    recommendations = rec_row.data.get("recommendations") or []
                    if not recommendations:
                        continue

                    # Collect all keyword titles already queued or done for this site
                    existing_jobs = WPJob.query.filter(
                        WPJob.site_id == site.id,
                        WPJob.status.in_(["queued", "running", "done"]),
                        WPJob.kind == "ai_generate",
                    ).all()
                    existing_keywords = {
                        (j.payload or {}).get("primary_keyword", "").lower().strip()
                        for j in existing_jobs
                    }

                    queued_today = 0

                    for cluster in recommendations:
                        if queued_today >= daily_limit:
                            break

                        cluster_name = cluster.get("cluster_name") or ""
                        pillar_topic = cluster.get("pillar_topic") or ""
                        supporting = cluster.get("supporting_topics") or []

                        # Queue pillar post first if not already written
                        topics_to_write = []
                        if pillar_topic:
                            topics_to_write.append({
                                "title": pillar_topic,
                                "is_pillar": True,
                            })
                        for st in supporting:
                            topics_to_write.append({
                                "title": st if isinstance(st, str) else (st.get("title") or ""),
                                "is_pillar": False,
                            })

                        for topic in topics_to_write:
                            if queued_today >= daily_limit:
                                break
                            kw = topic["title"].strip()
                            if not kw:
                                continue
                            if kw.lower() in existing_keywords:
                                app.logger.debug(
                                    "[CRON] content_queue: skipping already-queued topic '%s'", kw
                                )
                                continue

                            payload = {
                                "primary_keyword": kw,
                                "cluster_name": cluster_name,
                                "is_pillar": topic["is_pillar"],
                                "supporting_context": (
                                    f"This post is part of the '{cluster_name}' topic cluster. "
                                    f"Pillar topic: {pillar_topic}. "
                                    f"Other supporting topics: {', '.join(t['title'] for t in topics_to_write if t['title'] != kw)}"
                                ),
                                "word_count": "1200" if topic["is_pillar"] else "900",
                                "status": "draft" if needs_approval else "publish",
                                "needs_approval": needs_approval,
                                "require_approval": needs_approval,
                                "source": "autopilot_cluster",
                                # AEO optimisation flags
                                "content_format": "aeo_optimized",
                                "icp": "field_service",
                                "include_schema": ["FAQPage", "HowTo"],
                                "aeo_signals": {
                                    "use_question_headings": True,
                                    "direct_answer_per_h2": True,
                                },
                            }

                            job = WPJob(
                                site_id=site.id,
                                kind="ai_generate",
                                payload=payload,
                            )
                            db.session.add(job)
                            existing_keywords.add(kw.lower())
                            queued_today += 1
                            app.logger.info(
                                "[CRON] content_queue: queued '%s' for site %d (cluster: %s)",
                                kw, site.id, cluster_name,
                            )

                    if queued_today:
                        db.session.commit()
                        app.logger.info(
                            "[CRON] content_queue: queued %d post(s) for site %d", queued_today, site.id
                        )

                except Exception:
                    app.logger.exception("[CRON] content_queue failed for site %d", site.id)

        except Exception:
            app.logger.exception("[CRON] _run_daily_content_queue outer failure")


def _run_daily_knowledge_refresh(app):
    """
    Daily: refresh the agent knowledge cache from all approved external sources.
    Sources flagged as 'weekly' are only fetched if their last fetch was >6 days ago.
    Skipped if the ANTHROPIC_API_KEY is not configured (summarisation requires Claude).
    """
    with app.app_context():
        try:
            if not (app.config.get("ANTHROPIC_API_KEY") or __import__("os").getenv("ANTHROPIC_API_KEY")):
                app.logger.info("[CRON] knowledge_refresh: ANTHROPIC_API_KEY not set — skipping")
                return

            from app.services.agent_knowledge_service import refresh_all_approved_sources
            counts = refresh_all_approved_sources(force=False)
            app.logger.info(
                "[CRON] knowledge_refresh: %d updated, %d skipped, %d failed",
                counts["success"], counts["skipped"], counts["failed"],
            )
        except Exception:
            app.logger.exception("[CRON] _run_daily_knowledge_refresh outer failure")


# =========================
# Social Listening
# =========================

def _run_daily_social_listen(app):
    """
    For each user with social_listen_config.enabled=1 and schedule='daily':
      crawl → score → draft → store → send email digest.
    """
    import json as _json
    from sqlalchemy import text as _text

    with app.app_context():
        from app import db

        try:
            rows = db.session.execute(_text("""
                SELECT slc.user_id, slc.topics, slc.sources, slc.email_recipient
                FROM social_listen_config slc
                WHERE slc.enabled = 1 AND slc.schedule = 'daily'
            """)).mappings().all()
        except Exception:
            app.logger.exception("[CRON] social_listen: could not query config table")
            return

        for row in rows:
            user_id = row["user_id"]
            try:
                topics = _json.loads(row["topics"] or "[]")
                sources = _json.loads(row["sources"] or "[]")
                email_recipient = (row["email_recipient"] or "").strip()

                if not topics:
                    topics = ["demand generation", "B2B marketing"]
                if not sources:
                    sources = ["google_news", "google_search", "reddit"]

                from app.social_listen.crawler import crawl_opportunities
                from app.social_listen.scorer import score_and_filter
                from app.social_listen.drafter import draft_content
                from app.social_listen.emailer import generate_tokens, send_opportunity_digest

                raw = crawl_opportunities(topics, sources)
                scored = score_and_filter(raw)
                drafted = [draft_content(item) for item in scored]
                drafted = generate_tokens(drafted)

                stored = []
                for item in drafted:
                    db.session.execute(_text("""
                        INSERT INTO social_opportunities
                            (user_id, source, source_url, author, original_content, topic,
                             ai_score, ai_reason, draft_comment, draft_post,
                             status, email_token, created_at)
                        VALUES
                            (:uid, :source, :source_url, :author, :content, :topic,
                             :score, :reason, :comment, :post,
                             'new', :token, NOW())
                        ON DUPLICATE KEY UPDATE status = 'new'
                    """), {
                        "uid": user_id,
                        "source": item.get("source", ""),
                        "source_url": (item.get("source_url") or "")[:1000],
                        "author": (item.get("author") or "")[:200],
                        "content": item.get("original_content") or "",
                        "topic": (item.get("topic") or "")[:200],
                        "score": item.get("ai_score", 5.0),
                        "reason": item.get("ai_reason") or "",
                        "comment": item.get("draft_comment") or "",
                        "post": item.get("draft_post") or "",
                        "token": item["email_token"],
                    })
                    stored.append(item)
                db.session.commit()

                if email_recipient and stored:
                    for item in stored:
                        db.session.execute(_text(
                            "UPDATE social_opportunities SET status='emailed' WHERE email_token=:tok"
                        ), {"tok": item["email_token"]})
                    db.session.commit()
                    base_url = app.config.get("BASE_URL", "").rstrip("/")
                    send_opportunity_digest(email_recipient, stored, base_url)
                    app.logger.info(
                        "[CRON] social_listen: sent %d opps to %s (user %s)",
                        len(stored), email_recipient, user_id,
                    )
                else:
                    app.logger.info(
                        "[CRON] social_listen: stored %d opps for user %s (no email)",
                        len(stored), user_id,
                    )
            except Exception:
                app.logger.exception("[CRON] social_listen failed for user %s", user_id)
