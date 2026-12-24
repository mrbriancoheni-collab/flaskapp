import os
import smtplib
import logging
from datetime import date, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from flask import Blueprint, render_template, jsonify, request
from flask_login import current_user
from sqlalchemy import text

from app import db
from app.auth.utils import current_account_id

log = logging.getLogger(__name__)

weekly_briefing_bp = Blueprint("weekly_briefing_bp", __name__, url_prefix="/account/google/ads/weekly-briefing")


# ---------------------------------------------------------------------------
# Email helper
# ---------------------------------------------------------------------------

def _send_email(to: str, subject: str, html_body: str) -> bool:
    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = os.getenv("MAIL_DEFAULT_SENDER", os.getenv("ADMIN_ALERT_EMAIL", ""))
        msg["To"] = to
        msg.attach(MIMEText(html_body, "html"))

        host = os.getenv("MAIL_SERVER", "localhost")
        port = int(os.getenv("MAIL_PORT", "587"))
        user = os.getenv("MAIL_USERNAME", "")
        pwd = os.getenv("MAIL_PASSWORD", "")
        use_tls = os.getenv("MAIL_USE_TLS", "true").lower() == "true"

        with smtplib.SMTP(host, port, timeout=15) as server:
            if use_tls:
                server.starttls()
            if user:
                server.login(user, pwd)
            server.sendmail(msg["From"], [to], msg.as_string())
        return True
    except Exception as e:
        log.error("Weekly briefing email failed: %s", e)
        return False


# ---------------------------------------------------------------------------
# Data helpers
# ---------------------------------------------------------------------------

def _period_label(start: date, end: date) -> str:
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
              "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    if start.month == end.month:
        return f"{months[start.month - 1]} {start.day}–{end.day}"
    return f"{months[start.month - 1]} {start.day} – {months[end.month - 1]} {end.day}"


def _pct_change(new_val, old_val) -> float | None:
    if old_val and old_val != 0:
        return round((new_val - old_val) / old_val * 100, 1)
    return None


def _campaign_stats(aid: int, start: date, end: date) -> list[dict]:
    rows = db.session.execute(text("""
        SELECT
            c.id,
            c.name,
            COALESCE(SUM(s.cost_micros), 0) / 1000000.0 AS spend,
            COALESCE(SUM(s.conversions), 0)              AS conversions,
            COALESCE(SUM(s.clicks), 0)                   AS clicks,
            COALESCE(SUM(s.impressions), 0)              AS impressions
        FROM ads_campaigns c
        LEFT JOIN gads_stats_daily s
            ON s.entity_id = c.id AND s.entity_type = 'campaign'
            AND s.date BETWEEN :start AND :end
        WHERE c.account_id = :aid AND c.status = 'ENABLED'
        GROUP BY c.id, c.name
        ORDER BY spend DESC
    """), {"aid": aid, "start": str(start), "end": str(end)}).mappings().all()
    return [dict(r) for r in rows]


def _pending_actions(aid: int) -> int:
    row = db.session.execute(
        text("SELECT COUNT(*) AS cnt FROM ai_actions WHERE account_id=:aid AND status='pending'"),
        {"aid": aid}
    ).mappings().first()
    return int(row["cnt"]) if row else 0


def _business_name(aid: int) -> str:
    try:
        row = db.session.execute(
            text("SELECT business_name FROM account_profile WHERE account_id=:aid LIMIT 1"),
            {"aid": aid}
        ).mappings().first()
        if row and row["business_name"]:
            return row["business_name"]
    except Exception:
        pass
    return "Your Business"


# ---------------------------------------------------------------------------
# Core briefing generator
# ---------------------------------------------------------------------------

def generate_briefing(aid: int) -> dict:
    today = date.today()
    this_start = today - timedelta(days=7)
    this_end = today - timedelta(days=1)
    last_start = today - timedelta(days=14)
    last_end = today - timedelta(days=8)

    this_campaigns = _campaign_stats(aid, this_start, this_end)
    last_campaigns = _campaign_stats(aid, last_start, last_end)

    if not this_campaigns:
        return {"has_data": False, "business_name": _business_name(aid), "period": _period_label(this_start, this_end)}

    # Account totals
    spend_this = sum(c["spend"] for c in this_campaigns)
    conv_this = sum(c["conversions"] for c in this_campaigns)
    spend_last = sum(c["spend"] for c in last_campaigns)
    conv_last = sum(c["conversions"] for c in last_campaigns)

    cpa_this = round(spend_this / conv_this, 2) if conv_this > 0 else None
    cpa_last = round(spend_last / conv_last, 2) if conv_last > 0 else None

    # Build last-week lookup
    last_by_id = {c["id"]: c for c in last_campaigns}

    # ONE WIN: best CPA improvement or most new conversions
    win_headline = "Keep it up"
    win_detail = "Your account is running. Check back next week for trends."
    best_campaign = None

    for c in this_campaigns:
        if c["conversions"] > 0:
            best_campaign = c
            break

    if best_campaign:
        cpa = round(best_campaign["spend"] / best_campaign["conversions"], 2) if best_campaign["conversions"] else None
        prev = last_by_id.get(best_campaign["id"])
        if prev and prev["conversions"] > 0:
            prev_cpa = round(prev["spend"] / prev["conversions"], 2)
            if cpa and cpa < prev_cpa:
                improvement = round((prev_cpa - cpa) / prev_cpa * 100, 0)
                win_headline = f"CPA improved {improvement:.0f}% on {best_campaign['name']}"
                win_detail = f"Cost per lead dropped from ${prev_cpa:.2f} to ${cpa:.2f} this week."
            else:
                win_headline = f"{best_campaign['name']} generated {int(best_campaign['conversions'])} leads"
                win_detail = f"Spent ${best_campaign['spend']:.2f} at ${cpa:.2f}/lead." if cpa else ""
        else:
            leads = int(best_campaign["conversions"])
            cpa_str = f" at ${cpa:.2f}/lead" if cpa else ""
            win_headline = f"{best_campaign['name']}: {leads} lead{'s' if leads != 1 else ''}{cpa_str}"
            win_detail = "Up from 0 conversions last week — campaign is picking up." if not prev or not prev["conversions"] else ""

    # ONE FIX
    fix_headline = "Review your search terms"
    fix_detail = "Adding negative keywords regularly keeps budget focused on buyers."
    fix_url = "/account/google/ads/keyword-opportunities"

    # Priority: campaign with spend > $20 and 0 conversions this week
    for c in sorted(this_campaigns, key=lambda x: -x["spend"]):
        if c["spend"] > 20 and c["conversions"] == 0:
            fix_headline = f"{c['name']} spent ${c['spend']:.0f} with 0 leads"
            fix_detail = f"This campaign had no conversions this week. Review its keywords and landing page."
            fix_url = "/account/google/ads/quality-score"
            break
    else:
        # Check for conversion drop > 50%
        if conv_last > 0 and conv_this < conv_last * 0.5:
            drop = round((conv_last - conv_this) / conv_last * 100, 0)
            fix_headline = f"Lead volume dropped {drop:.0f}% this week"
            fix_detail = "Conversions fell significantly. Check your conversion tracking and landing pages."
            fix_url = "/account/google/ads/pacing"
        # Check for spend spike > 30%
        elif spend_last > 0 and spend_this > spend_last * 1.3:
            spike = round((spend_this - spend_last) / spend_last * 100, 0)
            fix_headline = f"Spend jumped {spike:.0f}% this week"
            fix_detail = "Budget is running faster than usual. Check for new broad match terms or bid changes."
            fix_url = "/account/google/ads/pacing"

    # ONE WATCH
    watch_headline = "Monitor impression share"
    watch_detail = "If you're losing impression share, competitors are outbidding you."

    # Check for a campaign spending 95%+ of daily budget
    for c in this_campaigns:
        try:
            budget_row = db.session.execute(
                text("SELECT daily_budget FROM ads_campaigns WHERE id=:cid"),
                {"cid": c["id"]}
            ).mappings().first()
            if budget_row and budget_row["daily_budget"]:
                budget_total = budget_row["daily_budget"] * 7
                if budget_total > 0 and c["spend"] >= budget_total * 0.95:
                    watch_headline = f"{c['name']} may be budget-limited"
                    watch_detail = "This campaign is spending near its full budget. Increasing budget could unlock more leads."
                    break
        except Exception:
            pass

    pending = _pending_actions(aid)

    top_campaigns = []
    for c in this_campaigns[:3]:
        cpa_val = round(c["spend"] / c["conversions"], 2) if c["conversions"] > 0 else None
        top_campaigns.append({
            "name": c["name"],
            "spend": round(c["spend"], 2),
            "conversions": c["conversions"],
            "cpa": cpa_val,
        })

    best_camp_out = None
    if best_campaign:
        best_cpa = round(best_campaign["spend"] / best_campaign["conversions"], 2) if best_campaign["conversions"] > 0 else None
        best_camp_out = {"name": best_campaign["name"], "conversions": best_campaign["conversions"], "cpa": best_cpa}

    return {
        "has_data": True,
        "business_name": _business_name(aid),
        "period": _period_label(this_start, this_end),
        "spend_this_week": round(spend_this, 2),
        "spend_last_week": round(spend_last, 2),
        "spend_change_pct": _pct_change(spend_this, spend_last),
        "conversions_this_week": conv_this,
        "conversions_last_week": conv_last,
        "conv_change_pct": _pct_change(conv_this, conv_last),
        "cpa_this_week": cpa_this,
        "cpa_last_week": cpa_last,
        "cpa_change_pct": _pct_change(cpa_this, cpa_last) if cpa_this and cpa_last else None,
        "win_headline": win_headline,
        "win_detail": win_detail,
        "fix_headline": fix_headline,
        "fix_detail": fix_detail,
        "fix_url": fix_url,
        "watch_headline": watch_headline,
        "watch_detail": watch_detail,
        "pending_actions_count": pending,
        "best_campaign": best_camp_out,
        "top_campaigns": top_campaigns,
    }


# ---------------------------------------------------------------------------
# Email HTML builder
# ---------------------------------------------------------------------------

def _build_email_html(briefing: dict) -> str:
    base_url = os.getenv("BASE_URL", "https://app.grittie.com")

    def arrow(pct, invert=False):
        """Return colored arrow + pct. invert=True means lower is better (CPA)."""
        if pct is None:
            return '<span style="color:#6b7280;">—</span>'
        if invert:
            good = pct < 0
        else:
            good = pct >= 0
        color = "#16a34a" if good else "#dc2626"
        sym = "▲" if pct >= 0 else "▼"
        return f'<span style="color:{color};font-weight:600;">{sym} {abs(pct):.1f}%</span>'

    conv_this = briefing.get("conversions_this_week", 0)
    spend_this = briefing.get("spend_this_week", 0)
    cpa_this = briefing.get("cpa_this_week")

    top_rows = ""
    for c in briefing.get("top_campaigns", []):
        cpa_str = f"${c['cpa']:.2f}" if c["cpa"] else "—"
        top_rows += f"""
        <tr>
          <td style="padding:8px 12px;border-bottom:1px solid #f3f4f6;font-size:13px;color:#374151;">{c['name']}</td>
          <td style="padding:8px 12px;border-bottom:1px solid #f3f4f6;font-size:13px;color:#374151;text-align:right;">${c['spend']:.0f}</td>
          <td style="padding:8px 12px;border-bottom:1px solid #f3f4f6;font-size:13px;color:#374151;text-align:right;">{int(c['conversions'])}</td>
          <td style="padding:8px 12px;border-bottom:1px solid #f3f4f6;font-size:13px;color:#374151;text-align:right;">{cpa_str}</td>
        </tr>"""

    pending_banner = ""
    if briefing.get("pending_actions_count", 0) > 0:
        n = briefing["pending_actions_count"]
        pending_banner = f"""
        <tr><td>
          <div style="background:#fef3c7;border-left:4px solid #d97706;padding:14px 16px;margin:16px 0;border-radius:4px;">
            <span style="font-size:14px;color:#92400e;">You have <strong>{n} action{'s' if n != 1 else ''}</strong> waiting for your review.</span>
            <a href="{base_url}/account/google/ads/ai-actions" style="display:inline-block;margin-left:12px;background:#d97706;color:#fff;padding:4px 12px;border-radius:4px;font-size:13px;text-decoration:none;">Review Now →</a>
          </div>
        </td></tr>"""

    fix_url_full = base_url + briefing.get("fix_url", "/account/google/ads")

    html = f"""<!DOCTYPE html>
<html lang="en">
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>Weekly Google Ads Briefing</title></head>
<body style="margin:0;padding:0;background:#f9fafb;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;">
<table width="100%" cellpadding="0" cellspacing="0" style="background:#f9fafb;padding:24px 0;">
<tr><td align="center">
<table width="600" cellpadding="0" cellspacing="0" style="max-width:600px;width:100%;background:#fff;border-radius:8px;overflow:hidden;box-shadow:0 1px 3px rgba(0,0,0,0.1);">

  <!-- Header -->
  <tr><td style="background:#4f46e5;padding:28px 32px;">
    <div style="font-size:11px;color:#c7d2fe;text-transform:uppercase;letter-spacing:1px;margin-bottom:4px;">Weekly Google Ads Briefing</div>
    <div style="font-size:22px;color:#fff;font-weight:700;">{briefing.get('business_name','Your Business')}</div>
    <div style="font-size:13px;color:#c7d2fe;margin-top:4px;">{briefing.get('period','')}</div>
  </td></tr>

  <!-- Metrics row -->
  <tr><td style="padding:24px 32px 8px;">
    <table width="100%" cellpadding="0" cellspacing="0">
      <tr>
        <td style="text-align:center;padding:12px;background:#f8fafc;border-radius:8px;">
          <div style="font-size:28px;font-weight:700;color:#111827;">{int(conv_this)}</div>
          <div style="font-size:11px;color:#6b7280;margin-top:2px;">LEADS</div>
          <div style="font-size:12px;margin-top:4px;">{arrow(briefing.get('conv_change_pct'))}</div>
        </td>
        <td style="width:12px;"></td>
        <td style="text-align:center;padding:12px;background:#f8fafc;border-radius:8px;">
          <div style="font-size:28px;font-weight:700;color:#111827;">${spend_this:.0f}</div>
          <div style="font-size:11px;color:#6b7280;margin-top:2px;">SPEND</div>
          <div style="font-size:12px;margin-top:4px;">{arrow(briefing.get('spend_change_pct'), invert=True)}</div>
        </td>
        <td style="width:12px;"></td>
        <td style="text-align:center;padding:12px;background:#f8fafc;border-radius:8px;">
          <div style="font-size:28px;font-weight:700;color:#111827;">{"${:.0f}".format(cpa_this) if cpa_this else "—"}</div>
          <div style="font-size:11px;color:#6b7280;margin-top:2px;">COST/LEAD</div>
          <div style="font-size:12px;margin-top:4px;">{arrow(briefing.get('cpa_change_pct'), invert=True)}</div>
        </td>
      </tr>
    </table>
  </td></tr>

  <!-- Sections -->
  <tr><td style="padding:16px 32px 0;">

    <!-- WIN -->
    <div style="border-left:4px solid #16a34a;padding:14px 16px;background:#f0fdf4;border-radius:0 6px 6px 0;margin-bottom:12px;">
      <div style="font-size:11px;color:#15803d;text-transform:uppercase;font-weight:600;letter-spacing:.5px;margin-bottom:4px;">&#127942; This Week's Win</div>
      <div style="font-size:15px;font-weight:600;color:#166534;">{briefing.get('win_headline','')}</div>
      <div style="font-size:13px;color:#374151;margin-top:4px;">{briefing.get('win_detail','')}</div>
    </div>

    <!-- FIX -->
    <div style="border-left:4px solid #dc2626;padding:14px 16px;background:#fef2f2;border-radius:0 6px 6px 0;margin-bottom:12px;">
      <div style="font-size:11px;color:#b91c1c;text-transform:uppercase;font-weight:600;letter-spacing:.5px;margin-bottom:4px;">&#128272; One Thing to Fix</div>
      <div style="font-size:15px;font-weight:600;color:#991b1b;">{briefing.get('fix_headline','')}</div>
      <div style="font-size:13px;color:#374151;margin-top:4px;">{briefing.get('fix_detail','')}</div>
      <a href="{fix_url_full}" style="display:inline-block;margin-top:10px;background:#dc2626;color:#fff;padding:6px 16px;border-radius:4px;font-size:13px;text-decoration:none;font-weight:600;">Fix Now →</a>
    </div>

    <!-- WATCH -->
    <div style="border-left:4px solid #d97706;padding:14px 16px;background:#fffbeb;border-radius:0 6px 6px 0;margin-bottom:16px;">
      <div style="font-size:11px;color:#b45309;text-transform:uppercase;font-weight:600;letter-spacing:.5px;margin-bottom:4px;">&#128064; One Thing to Watch</div>
      <div style="font-size:15px;font-weight:600;color:#92400e;">{briefing.get('watch_headline','')}</div>
      <div style="font-size:13px;color:#374151;margin-top:4px;">{briefing.get('watch_detail','')}</div>
    </div>

  </td></tr>

  <!-- Pending actions -->
  {pending_banner}

  <!-- Top campaigns table -->
  <tr><td style="padding:0 32px 24px;">
    <div style="font-size:13px;font-weight:600;color:#374151;margin-bottom:8px;">Top Campaigns This Week</div>
    <table width="100%" cellpadding="0" cellspacing="0" style="border:1px solid #e5e7eb;border-radius:6px;overflow:hidden;">
      <tr style="background:#f9fafb;">
        <th style="padding:8px 12px;font-size:11px;color:#6b7280;text-align:left;font-weight:600;text-transform:uppercase;">Campaign</th>
        <th style="padding:8px 12px;font-size:11px;color:#6b7280;text-align:right;font-weight:600;text-transform:uppercase;">Spend</th>
        <th style="padding:8px 12px;font-size:11px;color:#6b7280;text-align:right;font-weight:600;text-transform:uppercase;">Leads</th>
        <th style="padding:8px 12px;font-size:11px;color:#6b7280;text-align:right;font-weight:600;text-transform:uppercase;">CPA</th>
      </tr>
      {top_rows if top_rows else '<tr><td colspan="4" style="padding:16px;text-align:center;color:#9ca3af;font-size:13px;">No campaign data yet</td></tr>'}
    </table>
    <div style="text-align:center;margin-top:16px;">
      <a href="{base_url}/account/google/ads" style="font-size:13px;color:#4f46e5;text-decoration:none;">View full dashboard →</a>
    </div>
  </td></tr>

  <!-- Footer -->
  <tr><td style="background:#f9fafb;padding:16px 32px;border-top:1px solid #e5e7eb;text-align:center;">
    <div style="font-size:11px;color:#9ca3af;">Sent by Grittie &nbsp;|&nbsp;
      <a href="{base_url}/account/settings" style="color:#9ca3af;">Manage preferences</a>
    </div>
  </td></tr>

</table>
</td></tr>
</table>
</body></html>"""
    return html


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@weekly_briefing_bp.get("/", endpoint="briefing_settings")
def briefing_settings():
    aid = current_account_id()
    return render_template("google/weekly_briefing.html", aid=aid)


@weekly_briefing_bp.get("/preview.json", endpoint="briefing_preview_json")
def briefing_preview_json():
    aid = current_account_id()
    return jsonify(generate_briefing(aid))


@weekly_briefing_bp.get("/preview", endpoint="briefing_preview")
def briefing_preview():
    aid = current_account_id()
    briefing = generate_briefing(aid)
    html = _build_email_html(briefing)
    return html, 200, {"Content-Type": "text/html"}


@weekly_briefing_bp.post("/send-test", endpoint="briefing_send_test")
def briefing_send_test():
    aid = current_account_id()
    to_email = None
    if current_user.is_authenticated:
        to_email = getattr(current_user, "email", None)
    if not to_email:
        try:
            row = db.session.execute(
                text("SELECT email FROM users WHERE id=:aid LIMIT 1"), {"aid": aid}
            ).mappings().first()
            to_email = row["email"] if row else None
        except Exception:
            pass
    if not to_email:
        return jsonify(ok=False, error="No email address found for your account."), 400

    briefing = generate_briefing(aid)
    if not briefing.get("has_data"):
        subject = "Your Weekly Google Ads Briefing (no data yet)"
    else:
        subject = f"Your Weekly Google Ads Briefing — {briefing.get('period','')}"

    html = _build_email_html(briefing)
    sent = _send_email(to_email, subject, html)
    if sent:
        return jsonify(ok=True, to=to_email)
    return jsonify(ok=False, error="Email send failed — check MAIL_SERVER settings."), 500
