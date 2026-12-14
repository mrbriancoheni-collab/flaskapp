# app/admin/ads_command_center_routes.py
"""
Admin routes for the Google Ads Command Center.
Manages up to 100 client accounts from one operator view.
"""
from __future__ import annotations

import csv
import io
import json
import logging
from datetime import date, datetime, timedelta

from flask import (
    Blueprint, flash, g, redirect, render_template,
    request, url_for, jsonify,
)

from app.auth.session_helpers import login_required
from app.auth.decorators import require_admin_cloaked as require_admin
from app.extensions import db
from app.models_command_center import (
    AccountFlag, AccountMetricsSnapshot, ApprovalRequest, BookedJob,
    CeilingTrackerEntry, ChangeLogEntry, ManagedAccount, SearchTermRecord,
)
from app.services.ads_flag_engine import (
    build_diagnosis_hints, compute_portfolio_vitals, run_flag_engine,
)
from app.services.cc_sync import (
    link_to_platform_account, provision_platform_account,
    sync_managed_account, sync_all_managed_accounts,
)

logger = logging.getLogger(__name__)

cc_bp = Blueprint("cc_bp", __name__, url_prefix="/admin/ads-command-center")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _get_account_or_404(account_id: int) -> ManagedAccount:
    acct = ManagedAccount.query.get(account_id)
    if not acct:
        from flask import abort
        abort(404)
    return acct


def _recent_snapshots(managed_account_id: int, days: int = 28):
    cutoff = date.today() - timedelta(days=days)
    return (
        AccountMetricsSnapshot.query
        .filter(
            AccountMetricsSnapshot.managed_account_id == managed_account_id,
            AccountMetricsSnapshot.snapshot_date >= cutoff,
        )
        .order_by(AccountMetricsSnapshot.snapshot_date.desc())
        .all()
    )


# ---------------------------------------------------------------------------
# Main dashboard
# ---------------------------------------------------------------------------

@cc_bp.get("/")
@login_required
@require_admin
def dashboard():
    filter_vital = request.args.get("flag")  # filter grid by vital key

    accounts = (
        ManagedAccount.query
        .filter(ManagedAccount.status == "active")
        .order_by(ManagedAccount.name)
        .all()
    )

    # Recompute flags for all accounts if requested
    if request.args.get("refresh") == "1":
        for acct in accounts:
            try:
                run_flag_engine(acct)
            except Exception:
                logger.exception("Flag engine error for account %s", acct.id)

    # Sort: red flags first, then amber, then clean
    def _sort_key(a):
        if a.has_red_flag:
            return 0
        if a.has_amber_flag:
            return 1
        return 2

    sorted_accounts = sorted(accounts, key=_sort_key)

    # Apply vital filter
    if filter_vital:
        sorted_accounts = [
            a for a in sorted_accounts
            if any(f.vital_key == filter_vital for f in a.active_flags)
        ]

    # Portfolio vitals
    vitals = compute_portfolio_vitals(accounts)

    # Pending approvals count
    pending_count = ApprovalRequest.query.filter_by(status="pending").count()

    # Pending search term decisions
    pending_terms = SearchTermRecord.query.filter_by(decision="pending").count()

    # Build grid rows with latest snapshot
    rows = []
    for acct in sorted_accounts:
        last_snap = (
            AccountMetricsSnapshot.query
            .filter_by(managed_account_id=acct.id)
            .order_by(AccountMetricsSnapshot.snapshot_date.desc())
            .first()
        )
        active_flags = acct.active_flags
        rows.append({
            "account": acct,
            "snapshot": last_snap,
            "flags": active_flags,
            "has_red": any(f.severity == "red" for f in active_flags),
            "has_amber": any(f.severity == "amber" for f in active_flags),
            "flag_hints": [f.hint for f in active_flags if f.hint][:2],
        })

    return render_template(
        "admin/ads_command_center.html",
        rows=rows,
        vitals=vitals,
        filter_vital=filter_vital,
        pending_count=pending_count,
        pending_terms=pending_terms,
        total_accounts=len(accounts),
        last_refresh=datetime.utcnow(),
    )


# ---------------------------------------------------------------------------
# Per-account detail
# ---------------------------------------------------------------------------

@cc_bp.get("/<int:account_id>")
@login_required
@require_admin
def account_detail(account_id: int):
    acct = _get_account_or_404(account_id)
    snapshots = _recent_snapshots(account_id, days=28)

    # Recompute flags
    if request.args.get("refresh") == "1":
        run_flag_engine(acct)

    active_flags = acct.active_flags
    diagnosis = build_diagnosis_hints(acct)

    # Sparkline data (last 14 days)
    sparkline_data = {
        "dates": [],
        "spend": [],
        "leads": [],
        "cpc": [],
    }
    for s in sorted(snapshots, key=lambda x: x.snapshot_date)[-14:]:
        sparkline_data["dates"].append(s.snapshot_date.strftime("%m/%d"))
        sparkline_data["spend"].append((s.spend_cents or 0) / 100)
        sparkline_data["leads"].append(s.leads_qualified or 0)
        sparkline_data["cpc"].append((s.cpc_cents or 0) / 100)

    # Recent changes
    recent_changes = (
        ChangeLogEntry.query
        .filter_by(managed_account_id=account_id)
        .order_by(ChangeLogEntry.created_at.desc())
        .limit(10)
        .all()
    )

    # Ceiling tracker
    ceiling_entries = (
        CeilingTrackerEntry.query
        .filter_by(managed_account_id=account_id)
        .order_by(CeilingTrackerEntry.week_start.desc())
        .limit(8)
        .all()
    )

    # Pending search terms
    pending_terms = (
        SearchTermRecord.query
        .filter_by(managed_account_id=account_id, decision="pending")
        .order_by(SearchTermRecord.cost_cents.desc())
        .limit(20)
        .all()
    )

    # Pending approvals
    pending_approvals = (
        ApprovalRequest.query
        .filter_by(managed_account_id=account_id, status="pending")
        .order_by(ApprovalRequest.created_at.desc())
        .all()
    )

    return render_template(
        "admin/ads_account_detail.html",
        account=acct,
        snapshots=snapshots,
        active_flags=active_flags,
        diagnosis=diagnosis,
        sparkline_data=json.dumps(sparkline_data),
        recent_changes=recent_changes,
        ceiling_entries=ceiling_entries,
        pending_terms=pending_terms,
        pending_approvals=pending_approvals,
    )


# ---------------------------------------------------------------------------
# Account management (add / edit / pause)
# ---------------------------------------------------------------------------

@cc_bp.get("/accounts/new")
@login_required
@require_admin
def account_new():
    return render_template("admin/ads_account_form.html", account=None)


@cc_bp.post("/accounts/new")
@login_required
@require_admin
def account_new_post():
    f = request.form
    acct = ManagedAccount(
        name=f["name"],
        google_customer_id=f["google_customer_id"].replace("-", ""),
        manager_customer_id=f.get("manager_customer_id", "").replace("-", "") or None,
        industry=f.get("industry", "home_services"),
        timezone=f.get("timezone", "America/New_York"),
        plan_monthly_cents=int(float(f.get("plan_monthly", 0)) * 100) or None,
        allowable_cpbj_cents=int(float(f.get("allowable_cpbj", 0)) * 100) or None,
        monthly_ad_budget_cents=int(float(f.get("monthly_ad_budget", 0)) * 100) or None,
    )
    db.session.add(acct)
    db.session.commit()
    flash(f"Account '{acct.name}' added.", "success")
    return redirect(url_for("cc_bp.dashboard"))


@cc_bp.get("/accounts/<int:account_id>/edit")
@login_required
@require_admin
def account_edit(account_id: int):
    acct = _get_account_or_404(account_id)
    return render_template("admin/ads_account_form.html", account=acct)


@cc_bp.post("/accounts/<int:account_id>/edit")
@login_required
@require_admin
def account_edit_post(account_id: int):
    acct = _get_account_or_404(account_id)
    f = request.form
    acct.name = f.get("name", acct.name)
    acct.industry = f.get("industry", acct.industry)
    acct.timezone = f.get("timezone", acct.timezone)
    acct.plan_monthly_cents = int(float(f.get("plan_monthly", 0)) * 100) or None
    acct.allowable_cpbj_cents = int(float(f.get("allowable_cpbj", 0)) * 100) or None
    acct.monthly_ad_budget_cents = int(float(f.get("monthly_ad_budget", 0)) * 100) or None
    acct.notes = f.get("notes", acct.notes)
    db.session.commit()
    flash("Account updated.", "success")
    return redirect(url_for("cc_bp.account_detail", account_id=account_id))


@cc_bp.post("/accounts/<int:account_id>/link")
@login_required
@require_admin
def account_link(account_id: int):
    """Link a managed account to an existing platform user account."""
    acct = _get_account_or_404(account_id)
    platform_account_id = request.form.get("platform_account_id", type=int)
    if not platform_account_id:
        flash("Select a platform account to link.", "error")
        return redirect(url_for("cc_bp.account_edit", account_id=account_id))
    try:
        link_to_platform_account(acct, platform_account_id)
        flash(f"Linked to platform account #{platform_account_id}. Run a sync to pull data.", "success")
    except ValueError as e:
        flash(str(e), "error")
    return redirect(url_for("cc_bp.account_detail", account_id=account_id))


@cc_bp.post("/accounts/<int:account_id>/provision")
@login_required
@require_admin
def account_provision(account_id: int):
    """Provision a shadow platform account using the MCC refresh token."""
    acct = _get_account_or_404(account_id)
    mcc_refresh_token = request.form.get("mcc_refresh_token", "").strip()
    if not mcc_refresh_token:
        flash("Paste the MCC refresh token.", "error")
        return redirect(url_for("cc_bp.account_edit", account_id=account_id))
    try:
        provision_platform_account(acct, mcc_refresh_token)
        flash("Account provisioned. Run a sync to pull data.", "success")
    except Exception as e:
        logger.exception("provision failed for account %s", account_id)
        flash(f"Provision failed: {e}", "error")
    return redirect(url_for("cc_bp.account_detail", account_id=account_id))


@cc_bp.post("/accounts/<int:account_id>/sync")
@login_required
@require_admin
def account_sync(account_id: int):
    """Trigger an on-demand sync for one account."""
    acct = _get_account_or_404(account_id)
    if not acct.platform_account_id:
        flash("Connect this account first (link to platform account or provision via MCC).", "error")
        return redirect(url_for("cc_bp.account_detail", account_id=account_id))
    result = sync_managed_account(acct, days=30)
    errors = result.get("errors") or ([result["error"]] if result.get("error") else [])
    if errors:
        flash(f"Sync completed with errors: {'; '.join(errors)}", "warning")
    else:
        flash(
            f"Sync complete — {result.get('campaigns_synced', 0)} campaigns, "
            f"{result.get('keywords_synced', 0)} keywords.",
            "success",
        )
    return redirect(url_for("cc_bp.account_detail", account_id=account_id))


@cc_bp.post("/sync-all")
@login_required
@require_admin
def sync_all():
    """Trigger nightly sync for all active managed accounts (use from cron or manually)."""
    results = sync_all_managed_accounts(days=2)
    ok = sum(1 for r in results.values() if not r.get("error"))
    flash(f"Synced {ok}/{len(results)} accounts.", "success")
    return redirect(url_for("cc_bp.dashboard"))


@cc_bp.post("/accounts/<int:account_id>/pause")
@login_required
@require_admin
def account_pause(account_id: int):
    acct = _get_account_or_404(account_id)
    acct.status = "paused" if acct.status == "active" else "active"
    db.session.commit()
    flash(f"Account {acct.status}.", "info")
    return redirect(url_for("cc_bp.dashboard"))


# ---------------------------------------------------------------------------
# Flag snooze
# ---------------------------------------------------------------------------

@cc_bp.post("/flags/<int:flag_id>/snooze")
@login_required
@require_admin
def flag_snooze(flag_id: int):
    flag = AccountFlag.query.get_or_404(flag_id)
    days = int(request.form.get("days", 7))
    reason = request.form.get("reason", "").strip()
    if not reason:
        flash("Snooze reason is required.", "error")
        return redirect(request.referrer or url_for("cc_bp.dashboard"))
    flag.status = "snoozed"
    flag.snooze_reason = reason
    flag.snooze_until = datetime.utcnow() + timedelta(days=days)
    db.session.commit()
    flash(f"Flag snoozed for {days} days.", "success")
    return redirect(request.referrer or url_for("cc_bp.dashboard"))


# ---------------------------------------------------------------------------
# Search term triage
# ---------------------------------------------------------------------------

@cc_bp.get("/search-terms")
@login_required
@require_admin
def search_terms():
    account_id = request.args.get("account_id", type=int)
    decision_filter = request.args.get("decision", "pending")

    q = SearchTermRecord.query
    if account_id:
        q = q.filter_by(managed_account_id=account_id)
    if decision_filter and decision_filter != "all":
        q = q.filter_by(decision=decision_filter)

    terms = q.order_by(SearchTermRecord.cost_cents.desc()).limit(200).all()
    accounts = ManagedAccount.query.filter_by(status="active").order_by(ManagedAccount.name).all()

    return render_template(
        "admin/ads_search_terms.html",
        terms=terms,
        accounts=accounts,
        account_id=account_id,
        decision_filter=decision_filter,
    )


@cc_bp.post("/search-terms/<int:term_id>/decide")
@login_required
@require_admin
def search_term_decide(term_id: int):
    record = SearchTermRecord.query.get_or_404(term_id)
    decision = request.form.get("decision")
    if decision not in ("keep", "negate", "review"):
        flash("Invalid decision.", "error")
        return redirect(request.referrer or url_for("cc_bp.search_terms"))
    record.decision = decision
    record.decided_at = datetime.utcnow()
    record.decided_by = getattr(g, "user", None) and g.user.email or "admin"
    db.session.commit()
    return redirect(request.referrer or url_for("cc_bp.search_terms"))


@cc_bp.post("/search-terms/bulk-decide")
@login_required
@require_admin
def search_terms_bulk():
    ids = request.form.getlist("term_ids")
    decision = request.form.get("decision")
    if not ids or decision not in ("keep", "negate", "review"):
        flash("Select terms and a valid decision.", "error")
        return redirect(url_for("cc_bp.search_terms"))
    admin_email = getattr(g, "user", None) and g.user.email or "admin"
    now = datetime.utcnow()
    for tid in ids:
        r = SearchTermRecord.query.get(int(tid))
        if r:
            r.decision = decision
            r.decided_at = now
            r.decided_by = admin_email
    db.session.commit()
    flash(f"Marked {len(ids)} terms as '{decision}'.", "success")
    return redirect(url_for("cc_bp.search_terms"))


# ---------------------------------------------------------------------------
# Booked job CSV import
# ---------------------------------------------------------------------------

@cc_bp.get("/booked-jobs")
@login_required
@require_admin
def booked_jobs():
    account_id = request.args.get("account_id", type=int)
    accounts = ManagedAccount.query.filter_by(status="active").order_by(ManagedAccount.name).all()
    jobs = []
    if account_id:
        jobs = (
            BookedJob.query
            .filter_by(managed_account_id=account_id)
            .order_by(BookedJob.job_date.desc())
            .limit(100)
            .all()
        )
    return render_template(
        "admin/ads_booked_jobs.html",
        accounts=accounts,
        jobs=jobs,
        account_id=account_id,
    )


@cc_bp.post("/booked-jobs/import")
@login_required
@require_admin
def booked_jobs_import():
    account_id = request.form.get("account_id", type=int)
    if not account_id:
        flash("Select an account.", "error")
        return redirect(url_for("cc_bp.booked_jobs"))

    file = request.files.get("csv_file")
    if not file or not file.filename.endswith(".csv"):
        flash("Upload a CSV file.", "error")
        return redirect(url_for("cc_bp.booked_jobs"))

    content = file.read().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content))
    batch = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    added = 0

    for row in reader:
        try:
            job_date = date.fromisoformat(row.get("job_date") or row.get("date") or "")
        except ValueError:
            continue
        job = BookedJob(
            managed_account_id=account_id,
            job_date=job_date,
            source=row.get("source", ""),
            gclid=row.get("gclid", "") or None,
            revenue_cents=int(float(row.get("revenue", 0) or 0) * 100),
            ad_cost_cents=int(float(row.get("ad_cost", 0) or 0) * 100),
            import_batch=batch,
            notes=row.get("notes", ""),
        )
        db.session.add(job)
        added += 1

    db.session.commit()
    flash(f"Imported {added} booked jobs.", "success")
    return redirect(url_for("cc_bp.booked_jobs", account_id=account_id))


# ---------------------------------------------------------------------------
# Approvals queue
# ---------------------------------------------------------------------------

@cc_bp.get("/approvals")
@login_required
@require_admin
def approvals():
    status_filter = request.args.get("status", "pending")
    q = ApprovalRequest.query
    if status_filter != "all":
        q = q.filter_by(status=status_filter)
    items = q.order_by(ApprovalRequest.created_at.desc()).limit(100).all()

    return render_template(
        "admin/ads_approvals.html",
        items=items,
        status_filter=status_filter,
    )


@cc_bp.post("/approvals/<int:req_id>/approve")
@login_required
@require_admin
def approval_approve(req_id: int):
    req = ApprovalRequest.query.get_or_404(req_id)
    admin_email = getattr(g, "user", None) and g.user.email or "admin"
    req.status = "approved"
    req.reviewed_by = admin_email
    req.reviewed_at = datetime.utcnow()
    db.session.commit()
    # TODO: wire to Google Ads write-back service (Phase 3)
    flash("Change approved. Write-back queued.", "success")
    return redirect(request.referrer or url_for("cc_bp.approvals"))


@cc_bp.post("/approvals/<int:req_id>/reject")
@login_required
@require_admin
def approval_reject(req_id: int):
    req = ApprovalRequest.query.get_or_404(req_id)
    admin_email = getattr(g, "user", None) and g.user.email or "admin"
    req.status = "rejected"
    req.reviewed_by = admin_email
    req.reviewed_at = datetime.utcnow()
    db.session.commit()
    flash("Change rejected.", "info")
    return redirect(request.referrer or url_for("cc_bp.approvals"))


# ---------------------------------------------------------------------------
# API endpoints (for dashboard JS)
# ---------------------------------------------------------------------------

@cc_bp.get("/api/vitals")
@login_required
@require_admin
def api_vitals():
    accounts = ManagedAccount.query.filter_by(status="active").all()
    vitals = compute_portfolio_vitals(accounts)
    return jsonify(vitals)


@cc_bp.get("/api/account/<int:account_id>/sparkline")
@login_required
@require_admin
def api_sparkline(account_id: int):
    snaps = _recent_snapshots(account_id, days=14)
    data = [
        {
            "date": s.snapshot_date.isoformat(),
            "spend": (s.spend_cents or 0) / 100,
            "leads": s.leads_qualified or 0,
            "cpc": (s.cpc_cents or 0) / 100,
        }
        for s in sorted(snaps, key=lambda x: x.snapshot_date)
    ]
    return jsonify(data)
