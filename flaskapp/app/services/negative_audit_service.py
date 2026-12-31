"""
Negative keyword audit — catches negative keywords that may be blocking good leads.

Fetches negatives via Google Ads API, cross-checks against converting search terms
in the local DB, scores each for risk, and can email a report to the account owner.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

import requests
from flask import current_app
from sqlalchemy import text

from app.extensions import db

log = logging.getLogger(__name__)

_TABLE_CHECKED = False

# Service-category words — a negative containing these is likely a mistake
SERVICE_WORDS = {
    "plumber", "plumbing", "electrician", "electrical", "electric",
    "hvac", "heating", "cooling", "ac", "air conditioning",
    "roofer", "roofing", "roof", "gutter",
    "cleaning", "cleaner", "maid", "janitorial",
    "landscaping", "landscaper", "lawn", "mowing",
    "pest", "exterminator",
    "locksmith", "lockout",
    "garage", "garage door",
    "painter", "painting",
    "flooring", "carpet",
    "plumber", "drain", "sewer",
    "remodel", "remodeling", "renovation", "contractor",
    "handyman",
}

# Generic words that reduce risk (not actual service negatives)
GENERIC_JUNK = {
    "diy", "how to", "youtube", "reddit", "school", "job", "career",
    "salary", "forum", "free", "cheap", "yourself", "training",
    "certification", "diagram", "wholesale", "bulk", "coupon",
    "refund", "complaint", "scam", "fake",
}


def _ensure_table() -> None:
    global _TABLE_CHECKED
    if _TABLE_CHECKED:
        return
    try:
        db.session.execute(text("""
            CREATE TABLE IF NOT EXISTS negative_keyword_audit (
                id INT AUTO_INCREMENT PRIMARY KEY,
                account_id INT NOT NULL,
                keyword TEXT NOT NULL,
                keyword_fingerprint VARCHAR(64) NOT NULL,
                campaign_id BIGINT,
                campaign_name VARCHAR(255),
                negative_type ENUM('campaign','account') DEFAULT 'campaign',
                risk_score INT DEFAULT 0,
                risk_reasons JSON,
                converting_terms JSON,
                status ENUM('flagged','kept','removed') DEFAULT 'flagged',
                first_seen_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_checked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                reviewed_at TIMESTAMP NULL,
                UNIQUE KEY uq_neg_kw (account_id, keyword_fingerprint)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
        """))
        db.session.commit()
        _TABLE_CHECKED = True
    except Exception as exc:
        log.debug("negative_keyword_audit table check: %s", exc)


def _fp(account_id: int, keyword_text: str) -> str:
    return hashlib.sha256(f"{account_id}:{keyword_text.lower().strip()}".encode()).hexdigest()[:64]


def _get_gads_creds(aid: int):
    try:
        row = db.session.execute(
            text("SELECT customer_id FROM google_ads_accounts WHERE account_id=:aid LIMIT 1"),
            {"aid": aid},
        ).mappings().first()
        cid = row["customer_id"].replace("-", "") if row else None
        tok = db.session.execute(
            text("SELECT access_token FROM google_oauth_tokens WHERE account_id=:aid AND product='gads' ORDER BY id DESC LIMIT 1"),
            {"aid": aid},
        ).mappings().first()
        at = tok["access_token"] if tok else None
        return cid, at
    except Exception as exc:
        log.debug("_get_gads_creds error: %s", exc)
        return None, None


def _fetch_negatives_from_api(aid: int) -> list[dict]:
    """Fetch campaign-level negative keywords via Google Ads API."""
    cid, at = _get_gads_creds(aid)
    if not cid or not at:
        return []
    url = f"https://googleads.googleapis.com/v17/customers/{cid}/googleAds:searchStream"
    hdrs = {
        "Authorization": f"Bearer {at}",
        "developer-token": os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN", ""),
        "Content-Type": "application/json",
    }
    login = os.getenv("GOOGLE_ADS_LOGIN_CUSTOMER_ID", "")
    if login:
        hdrs["login-customer-id"] = login.replace("-", "")
    query = """
        SELECT campaign_criterion.keyword.text,
               campaign_criterion.keyword.match_type,
               campaign.id, campaign.name
        FROM campaign_criterion
        WHERE campaign_criterion.type = 'KEYWORD'
          AND campaign_criterion.negative = true
          AND campaign.status != 'REMOVED'
    """
    try:
        r = requests.post(url, headers=hdrs, json={"query": query}, timeout=30)
        if not r.ok:
            log.debug("GAQL negatives failed: %s %s", r.status_code, r.text[:200])
            return []
        negatives = []
        for batch in r.json():
            for row in batch.get("results", []):
                kw = row.get("campaignCriterion", {}).get("keyword", {})
                camp = row.get("campaign", {})
                negatives.append({
                    "keyword": kw.get("text", ""),
                    "match_type": kw.get("matchType", "BROAD"),
                    "campaign_id": camp.get("id"),
                    "campaign_name": camp.get("name", ""),
                })
        return negatives
    except Exception as exc:
        log.debug("_fetch_negatives_from_api error: %s", exc)
        return []


def _get_converting_terms(aid: int, keyword_text: str) -> list[dict]:
    """Find converting search terms that CONTAIN this keyword text."""
    kw = keyword_text.lower().strip()
    try:
        rows = db.session.execute(text("""
            SELECT query, conversions, clicks, cost
            FROM search_terms
            WHERE account_id = :aid
              AND conversions > 0
              AND LOWER(query) LIKE CONCAT('%', :kw, '%')
            ORDER BY conversions DESC
            LIMIT 10
        """), {"aid": aid, "kw": kw}).mappings().all()
        return [dict(r) for r in rows]
    except Exception as exc:
        log.debug("_get_converting_terms error: %s", exc)
        return []


def _score_keyword(keyword_text: str, converting_terms: list[dict]) -> tuple[int, list[str]]:
    """Return (risk_score, reasons) for a negative keyword."""
    kw = keyword_text.lower().strip()
    score = 0
    reasons = []

    # Converting term matches
    if len(converting_terms) >= 3:
        score += 70
        reasons.append(f"Blocks {len(converting_terms)} converting search terms")
    elif len(converting_terms) >= 1:
        score += 40
        reasons.append(f"Blocks {len(converting_terms)} converting search term(s)")

    # Service category match
    for svc in SERVICE_WORDS:
        if svc in kw:
            score += 25
            reasons.append(f"Contains service category word '{svc}'")
            break

    # Penalty: clearly junk/non-buyer modifier
    for junk in GENERIC_JUNK:
        if junk in kw:
            score -= 20
            reasons.append(f"Contains non-buyer modifier '{junk}' (reduces risk)")
            break

    return max(0, min(100, score)), reasons


def run_audit(account_id: int) -> dict:
    """
    Fetch negatives from Google Ads API, score each, upsert to DB.
    Returns {flagged: N, total_checked: M, keywords: [...]}
    """
    _ensure_table()
    negatives = _fetch_negatives_from_api(account_id)
    total_checked = len(negatives)
    flagged_count = 0

    for neg in negatives:
        kw_text = neg.get("keyword", "").strip()
        if not kw_text:
            continue
        fp = _fp(account_id, kw_text)
        converting = _get_converting_terms(account_id, kw_text)
        score, reasons = _score_keyword(kw_text, converting)

        try:
            db.session.execute(text("""
                INSERT INTO negative_keyword_audit
                    (account_id, keyword, keyword_fingerprint, campaign_id,
                     campaign_name, negative_type, risk_score, risk_reasons,
                     converting_terms, status, first_seen_at, last_checked_at)
                VALUES
                    (:aid, :kw, :fp, :cid, :cname, 'campaign',
                     :score, :reasons, :conv_terms, 'flagged', NOW(), NOW())
                ON DUPLICATE KEY UPDATE
                    risk_score     = VALUES(risk_score),
                    risk_reasons   = VALUES(risk_reasons),
                    converting_terms = VALUES(converting_terms),
                    last_checked_at = NOW(),
                    status = IF(status = 'flagged', 'flagged', status)
            """), {
                "aid": account_id,
                "kw": kw_text,
                "fp": fp,
                "cid": neg.get("campaign_id"),
                "cname": neg.get("campaign_name", ""),
                "score": score,
                "reasons": json.dumps(reasons),
                "conv_terms": json.dumps([
                    {"query": t["query"], "conversions": float(t["conversions"] or 0)}
                    for t in converting[:5]
                ]),
            })
            if score >= 40:
                flagged_count += 1
        except Exception as exc:
            log.debug("upsert negative_keyword_audit error: %s", exc)
            db.session.rollback()
            continue

    try:
        db.session.commit()
    except Exception as exc:
        log.debug("negative audit commit error: %s", exc)
        db.session.rollback()

    return {
        "flagged": flagged_count,
        "total_checked": total_checked,
        "keywords": get_flagged(account_id),
    }


def get_flagged(account_id: int) -> list[dict]:
    """Return all flagged keywords with risk_score >= 40, not yet reviewed."""
    _ensure_table()
    try:
        rows = db.session.execute(text("""
            SELECT id, keyword, keyword_fingerprint, campaign_name,
                   negative_type, risk_score, risk_reasons, converting_terms,
                   status, first_seen_at, last_checked_at
            FROM negative_keyword_audit
            WHERE account_id = :aid
              AND status = 'flagged'
              AND risk_score >= 40
            ORDER BY risk_score DESC, last_checked_at DESC
        """), {"aid": account_id}).mappings().all()
        result = []
        for r in rows:
            result.append({
                "id": r["id"],
                "keyword": r["keyword"],
                "fingerprint": r["keyword_fingerprint"],
                "campaign_name": r["campaign_name"],
                "negative_type": r["negative_type"],
                "risk_score": r["risk_score"],
                "risk_level": "high" if r["risk_score"] >= 70 else "medium",
                "reasons": json.loads(r["risk_reasons"]) if r["risk_reasons"] else [],
                "converting_terms": json.loads(r["converting_terms"]) if r["converting_terms"] else [],
                "status": r["status"],
                "first_seen_at": r["first_seen_at"].isoformat() if r["first_seen_at"] else None,
            })
        return result
    except Exception as exc:
        log.debug("get_flagged error: %s", exc)
        return []


def mark_kept(account_id: int, keyword_fingerprint: str) -> bool:
    _ensure_table()
    try:
        db.session.execute(text("""
            UPDATE negative_keyword_audit
            SET status = 'kept', reviewed_at = NOW()
            WHERE account_id = :aid AND keyword_fingerprint = :fp
        """), {"aid": account_id, "fp": keyword_fingerprint})
        db.session.commit()
        return True
    except Exception as exc:
        log.debug("mark_kept error: %s", exc)
        db.session.rollback()
        return False


def mark_removed(account_id: int, keyword_fingerprint: str) -> bool:
    _ensure_table()
    try:
        db.session.execute(text("""
            UPDATE negative_keyword_audit
            SET status = 'removed', reviewed_at = NOW()
            WHERE account_id = :aid AND keyword_fingerprint = :fp
        """), {"aid": account_id, "fp": keyword_fingerprint})
        db.session.commit()
        return True
    except Exception as exc:
        log.debug("mark_removed error: %s", exc)
        db.session.rollback()
        return False


def _build_email_html(flagged: list[dict], account_id: int, base_url: str = "") -> str:
    if not base_url:
        base_url = os.getenv("APP_BASE_URL", "https://app.grittie.io")

    rows_html = ""
    for kw in flagged:
        fp = kw["fingerprint"]
        badge_color = "#dc2626" if kw["risk_level"] == "high" else "#d97706"
        badge_label = "High Risk" if kw["risk_level"] == "high" else "Medium Risk"

        reasons_html = "".join(f"<li style='margin:2px 0;color:#374151;'>{r}</li>" for r in kw["reasons"])
        conv_html = ""
        for ct in kw["converting_terms"][:3]:
            conv_html += f"""<span style='display:inline-block;background:#fef3c7;border:1px solid #fcd34d;
                border-radius:9999px;padding:2px 10px;font-size:12px;margin:2px;'>
                {ct['query']} ({int(ct['conversions'])} conv.)</span>"""

        keep_url = f"{base_url}/account/google/ads/negative-audit/action?act=keep&fp={fp}&aid={account_id}"
        remove_url = f"{base_url}/account/google/ads/negative-audit/action?act=remove&fp={fp}&aid={account_id}"

        rows_html += f"""
        <div style="border:1px solid #e5e7eb;border-radius:8px;padding:16px;margin-bottom:16px;background:#fff;">
          <div style="display:flex;align-items:center;gap:12px;margin-bottom:10px;flex-wrap:wrap;">
            <code style="background:#f3f4f6;padding:4px 10px;border-radius:4px;font-size:15px;font-weight:bold;">
              -{kw['keyword']}
            </code>
            <span style="background:{badge_color};color:#fff;border-radius:9999px;padding:2px 10px;font-size:12px;font-weight:600;">
              {badge_label}
            </span>
            <span style="font-size:12px;color:#6b7280;">{kw['campaign_name']}</span>
          </div>
          <ul style="margin:0 0 8px 16px;padding:0;font-size:13px;">{reasons_html}</ul>
          {'<div style="margin-bottom:10px;"><strong style="font-size:12px;color:#374151;">Converting terms blocked:</strong><br>' + conv_html + '</div>' if conv_html else ''}
          <div style="margin-top:12px;display:flex;gap:10px;flex-wrap:wrap;">
            <a href="{remove_url}" style="background:#dc2626;color:#fff;padding:8px 18px;border-radius:6px;
               text-decoration:none;font-size:13px;font-weight:600;">Remove this negative</a>
            <a href="{keep_url}" style="background:#f3f4f6;color:#374151;padding:8px 18px;border-radius:6px;
               text-decoration:none;font-size:13px;font-weight:600;">Keep it</a>
          </div>
        </div>"""

    return f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;margin:0;padding:0;background:#f9fafb;">
  <div style="max-width:600px;margin:32px auto;background:#f9fafb;padding:0 16px;">
    <div style="background:#1e293b;border-radius:12px 12px 0 0;padding:24px;text-align:center;">
      <h1 style="color:#fff;margin:0;font-size:22px;">⚠️ Negative Keyword Alert</h1>
      <p style="color:#94a3b8;margin:8px 0 0;font-size:14px;">
        {len(flagged)} negative keyword{"s" if len(flagged) != 1 else ""} may be blocking good leads
      </p>
    </div>
    <div style="background:#fffbeb;border-left:4px solid #f59e0b;padding:14px 20px;font-size:13px;color:#92400e;">
      These keywords are in your negative list but match search terms that have converted.
      Review each one and decide to remove it (re-enables that traffic) or keep it (suppress future alerts).
    </div>
    <div style="padding:20px 0;">
      {rows_html}
    </div>
    <div style="text-align:center;padding:16px;font-size:12px;color:#9ca3af;">
      <a href="{base_url}/account/google/ads/negative-audit" style="color:#6366f1;">View full audit dashboard</a>
    </div>
  </div>
</body>
</html>"""


def send_audit_email(account_id: int) -> bool:
    """Send the flagged negative keyword report to the account owner."""
    flagged = get_flagged(account_id)
    if not flagged:
        return False  # Nothing to send

    # Find email address
    to_email = None
    try:
        row = db.session.execute(
            text("""
                SELECT u.email FROM users u
                JOIN account_users au ON au.user_id = u.id
                WHERE au.account_id = :aid
                ORDER BY au.id LIMIT 1
            """), {"aid": account_id}
        ).mappings().first()
        to_email = row["email"] if row else None
    except Exception:
        pass

    if not to_email:
        try:
            row = db.session.execute(
                text("SELECT email FROM users WHERE id=:aid LIMIT 1"),
                {"aid": account_id}
            ).mappings().first()
            to_email = row["email"] if row else None
        except Exception:
            pass

    if not to_email:
        log.debug("send_audit_email: no email found for account %s", account_id)
        return False

    subject = f"⚠️ {len(flagged)} negative keyword{'s' if len(flagged) != 1 else ''} may be blocking good leads"
    html = _build_email_html(flagged, account_id)

    try:
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = os.getenv("MAIL_DEFAULT_SENDER", os.getenv("ADMIN_ALERT_EMAIL", ""))
        msg["To"] = to_email
        msg.attach(MIMEText(html, "html"))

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
            server.sendmail(msg["From"], [to_email], msg.as_string())
        log.info("Negative audit email sent to %s", to_email)
        return True
    except Exception as exc:
        log.error("send_audit_email failed: %s", exc)
        return False
