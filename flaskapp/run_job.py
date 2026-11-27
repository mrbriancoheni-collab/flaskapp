#!/usr/bin/env python
"""
run_job.py — Execute a named background job outside of APScheduler.

Usage (cPanel cron or shell):
    python /home/revforge/flaskapp/run_job.py <job_name>

The job names map 1:1 to the functions in background_jobs.py.
Set DISABLE_SCHEDULER=1 in your .env so APScheduler does NOT also run
these jobs inside the Passenger worker process.

Exit codes:
    0  — job ran successfully
    1  — unknown job name or import error
    2  — job raised an exception
"""
from __future__ import annotations

import os
import sys
import logging
import time

# ── Bootstrap ────────────────────────────────────────────────────────────────
APP_ROOT = os.path.dirname(__file__)
if APP_ROOT not in sys.path:
    sys.path.insert(0, APP_ROOT)

os.environ.pop("PYTHONHOME", None)
os.environ.pop("PYTHONPATH", None)

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(APP_ROOT), '.env'), override=False)
load_dotenv(os.path.join(APP_ROOT, '.env'), override=False)

# Force scheduler off — this script IS the scheduler
os.environ.setdefault('DISABLE_SCHEDULER', '1')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [run_job] %(levelname)s %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler(os.path.join(APP_ROOT, 'run_job.log'), encoding='utf-8'),
    ]
)
log = logging.getLogger(__name__)


# ── Job registry ─────────────────────────────────────────────────────────────
# Maps the CLI name to the background_jobs function.
# Keep in sync with register_scheduled_jobs() in background_jobs.py.

JOB_REGISTRY = {
    # Data sync
    'gads_stats_sync':          'sync_stats_all_accounts',
    'gads_structure_sync':      'sync_structure_all_accounts',
    'fb_sync':                  'sync_fb_all_accounts',
    'call_view_sync':           'sync_call_view_all_accounts',
    'dayparting':               'sync_dayparting_all_accounts',
    'auction_insights':         'sync_auction_insights_all_accounts',
    'rsa_sync':                 'sync_rsa_assets_all_accounts',
    'skimmer':                  'sync_skimmer_all_accounts',
    'overlap_detection':        'run_overlap_detection_all_groups',
    'offline_conversions':      'upload_offline_conversions_all_accounts',
    'keyword_rankings':         'snapshot_keyword_rankings_all_accounts',

    # AI agents
    'gads_tactical_agents':     'run_tactical_agents',
    'gads_operational_agents':  'run_operational_agents',
    'gads_auto_executor':       'run_google_ads_auto_executor',
    'negative_keyword_agents':  'run_negative_keyword_agents',
    'strategic_orchestrator':   'run_strategic_orchestrator_all_accounts',
    'strategic_agents':         'run_strategic_agents',
    'fb_tactical_agents':       'run_fb_tactical_agents',
    'fb_operational_agents':    'run_fb_operational_agents',
    'wp_agents':                'run_wp_operational_agents',

    # Comms
    'weekly_digest':            'send_weekly_digest_all_accounts',
    'email_queue':              'process_email_queue',

    # Cron task entrypoints (cron_tasks.py)
    'minutely':                 '_cron_minutely',
    'hourly':                   '_cron_hourly',
    'daily':                    '_cron_daily',
}


def _run(job_name: str):
    from app import create_app
    app = create_app()

    # Special-case the cron_tasks entrypoints
    if job_name == '_cron_minutely':
        from app.cron_tasks import run_minutely
        from app import db
        with app.app_context():
            run_minutely(app, db)
        return

    if job_name == '_cron_hourly':
        from app.cron_tasks import run_hourly
        from app import db
        with app.app_context():
            run_hourly(app, db)
        return

    if job_name == '_cron_daily':
        from app.cron_tasks import run_daily
        from app import db
        with app.app_context():
            run_daily(app, db)
        return

    # All other jobs live in background_jobs
    from app import background_jobs
    func = getattr(background_jobs, job_name, None)
    if func is None:
        log.error("No function '%s' in background_jobs", job_name)
        sys.exit(1)

    func(app)


def main():
    if len(sys.argv) < 2:
        print("Usage: python run_job.py <job_name>")
        print("Available jobs:")
        for alias in sorted(JOB_REGISTRY):
            print(f"  {alias}")
        sys.exit(1)

    alias = sys.argv[1]
    fn_name = JOB_REGISTRY.get(alias)
    if fn_name is None:
        log.error("Unknown job '%s'. Run with no args to list jobs.", alias)
        sys.exit(1)

    log.info("Starting job: %s → %s", alias, fn_name)
    t0 = time.monotonic()
    try:
        _run(fn_name)
        elapsed = time.monotonic() - t0
        log.info("Job '%s' completed in %.1fs", alias, elapsed)
    except Exception:
        log.exception("Job '%s' raised an exception", alias)
        sys.exit(2)


if __name__ == '__main__':
    main()
