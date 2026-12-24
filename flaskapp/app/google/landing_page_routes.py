import re
import json
import time
import hashlib
from urllib.parse import quote as urlquote
from html.parser import HTMLParser

from flask import Blueprint, jsonify, render_template, current_app
from flask_login import login_required

from app.auth.utils import current_account_id

landing_page_bp = Blueprint("landing_page_bp", __name__, url_prefix="/account/google/ads/landing-pages")

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

TRUST_SIGNALS = [
    "licensed", "insured", "bonded", "certified", "years", "guarantee",
    "warranty", "review", "rated", "award", "bbb", "satisfaction", "trusted",
    "family owned", "emergency", "24/7", "same day",
]

PHONE_PATTERN = re.compile(r'\(?\d{3}\)?[\s\-\.]?\d{3}[\s\-\.]?\d{4}')
CTA_WORDS = [
    "call now", "call us", "contact us", "get a quote", "free estimate",
    "schedule", "book now", "request", "get started", "sign up", "submit",
    "click here", "learn more",
]

KEYWORD_GAQL = """
SELECT
  ad_group_criterion.keyword.text,
  ad_group_criterion.keyword.match_type,
  ad_group_criterion.final_urls,
  campaign.name,
  ad_group.name,
  metrics.impressions,
  metrics.clicks,
  metrics.cost_micros,
  metrics.conversions,
  ad_group_criterion.quality_info.landing_page_experience
FROM keyword_view
WHERE segments.date DURING LAST_30_DAYS
  AND ad_group_criterion.status != 'REMOVED'
  AND metrics.impressions > 100
ORDER BY metrics.cost_micros DESC
LIMIT 50
"""

# ---------------------------------------------------------------------------
# Google Ads API helpers
# ---------------------------------------------------------------------------

def _get_gads_creds(aid):
    from app import db
    from sqlalchemy import text
    try:
        row = db.session.execute(
            text("SELECT customer_id FROM google_ads_accounts WHERE account_id=:aid LIMIT 1"),
            {"aid": aid}
        ).mappings().first()
        cid = row["customer_id"].replace("-", "") if row else None
        tok = db.session.execute(
            text("SELECT access_token FROM google_oauth_tokens WHERE account_id=:aid AND product='gads' ORDER BY id DESC LIMIT 1"),
            {"aid": aid}
        ).mappings().first()
        at = tok["access_token"] if tok else None
        return cid, at
    except Exception:
        return None, None


def _gaql(aid, query):
    import requests, os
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
    try:
        r = requests.post(url, headers=hdrs, json={"query": query}, timeout=30)
        if not r.ok:
            return []
        rows = []
        for batch in r.json():
            rows.extend(batch.get("results", []))
        return rows
    except Exception:
        return []

# ---------------------------------------------------------------------------
# LP content parser
# ---------------------------------------------------------------------------

class _LPContentParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self.h1 = ""
        self.body_text = ""
        self._in_title = False
        self._in_h1 = False
        self._skip = False

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self._in_title = True
        if tag == "h1":
            self._in_h1 = True
        if tag in ("script", "style", "noscript"):
            self._skip = True

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "h1":
            self._in_h1 = False
        if tag in ("script", "style", "noscript"):
            self._skip = False

    def handle_data(self, data):
        if self._skip:
            return
        if self._in_title:
            self.title += data
        if self._in_h1:
            self.h1 += data
        if len(self.body_text) < 2000:
            self.body_text += " " + data


def _fetch_lp_content(url: str) -> dict:
    import urllib.request
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; GrittieBot/1.0)"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read(60000).decode("utf-8", errors="ignore")
        parser = _LPContentParser()
        parser.feed(html)
        text_lower = (parser.title + " " + parser.h1 + " " + parser.body_text).lower()
        return {
            "title": parser.title.strip(),
            "h1": parser.h1.strip(),
            "body_preview": parser.body_text[:300].strip(),
            "has_phone": bool(PHONE_PATTERN.search(html)),
            "has_form": "<form" in html.lower(),
            "has_cta": any(w in text_lower for w in CTA_WORDS),
            "trust_signal_count": sum(1 for s in TRUST_SIGNALS if s in text_lower),
            "has_viewport": 'name="viewport"' in html,
            "raw_text_lower": text_lower,
            "fetch_ok": True,
        }
    except Exception as e:
        return {"fetch_ok": False, "error": str(e)}


def _fetch_pagespeed(url: str) -> dict:
    import urllib.request
    try:
        psi_url = f"https://www.googleapis.com/pagespeedonline/v5/runPagespeed?url={urlquote(url)}&strategy=mobile"
        req = urllib.request.Request(psi_url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read())
        lr = data.get("lighthouseResult", {})
        cats = lr.get("categories", {})
        audits = lr.get("audits", {})
        score = (cats.get("performance", {}).get("score") or 0)
        return {
            "performance_score": round(score * 100),
            "lcp": audits.get("largest-contentful-paint", {}).get("displayValue", ""),
            "fcp": audits.get("first-contentful-paint", {}).get("displayValue", ""),
            "cls": audits.get("cumulative-layout-shift", {}).get("displayValue", ""),
            "speed_grade": "fast" if score >= 0.9 else ("needs_work" if score >= 0.5 else "slow"),
            "psi_ok": True,
        }
    except Exception:
        return {"psi_ok": False, "performance_score": None}


def _get_account_profile(aid: int) -> dict:
    from app import db
    from sqlalchemy import text
    try:
        row = db.session.execute(
            text("SELECT * FROM account_profile WHERE account_id=:aid LIMIT 1"),
            {"aid": aid}
        ).mappings().first()
        return dict(row) if row else {}
    except Exception:
        return {}

# ---------------------------------------------------------------------------
# Issue scoring
# ---------------------------------------------------------------------------

def _lp_issues(keyword: str, content: dict, pagespeed: dict, profile: dict, qs_lp_score: str) -> list:
    issues = []
    kw_words = [w for w in keyword.lower().split() if len(w) > 2]
    page_title_h1 = (content.get("title", "") + " " + content.get("h1", "")).lower()
    city = profile.get("city", "Your City") or "Your City"

    # Speed
    if pagespeed.get("psi_ok"):
        score = pagespeed.get("performance_score", 0) or 0
        if score < 50:
            issues.append({
                "severity": "critical",
                "message": f"Mobile speed score is {score}/100 — Google penalizes slow pages.",
                "fix": "Compress images, remove unused JavaScript, and enable browser caching.",
            })
        elif score < 75:
            issues.append({
                "severity": "warning",
                "message": f"Mobile speed is {score}/100. Aim for 75+.",
                "fix": "Run PageSpeed Insights for the top 3 specific improvements.",
            })

    # Keyword in title/H1
    if kw_words and content.get("fetch_ok"):
        if not any(w in page_title_h1 for w in kw_words):
            issues.append({
                "severity": "critical",
                "message": f"'{keyword}' doesn't appear in the page title or H1.",
                "fix": f"Update your H1 to include the keyword. Example: '{keyword.title()} Services in {city} — Free Estimates'",
            })

    # Contact method
    if content.get("fetch_ok"):
        if not content.get("has_phone") and not content.get("has_form"):
            issues.append({
                "severity": "critical",
                "message": "No phone number or contact form detected on this page.",
                "fix": "Add a click-to-call phone number and a simple quote request form.",
            })
        elif not content.get("has_phone"):
            issues.append({
                "severity": "warning",
                "message": "No phone number detected.",
                "fix": "Add your phone number above the fold with a click-to-call link.",
            })

    # Trust signals
    if content.get("fetch_ok") and content.get("trust_signal_count", 0) == 0:
        issues.append({
            "severity": "warning",
            "message": "No trust signals detected (reviews, licenses, guarantees).",
            "fix": "Add '5-star rated', 'licensed & insured', or years in business near the top of the page.",
        })

    # CTA
    if content.get("fetch_ok") and not content.get("has_cta"):
        issues.append({
            "severity": "warning",
            "message": "No clear call-to-action detected.",
            "fix": "Add a prominent button: 'Get a Free Quote', 'Call Now', or 'Schedule Today'.",
        })

    # Google QS sub-score
    if qs_lp_score == "BELOW_AVERAGE":
        issues.append({
            "severity": "warning",
            "message": "Google's landing page experience score is Below Average for this keyword.",
            "fix": "Ensure the keyword appears on the page and the page loads fast on mobile.",
        })

    return sorted(issues, key=lambda x: {"critical": 0, "warning": 1, "tip": 2}[x["severity"]])


def _grade(score: int) -> str:
    if score >= 85:
        return "A"
    if score >= 70:
        return "B"
    if score >= 55:
        return "C"
    if score >= 40:
        return "D"
    return "F"

# ---------------------------------------------------------------------------
# Main analysis
# ---------------------------------------------------------------------------

def analyze_landing_pages(aid: int) -> dict:
    gaql_rows = _gaql(aid, KEYWORD_GAQL)
    if not gaql_rows:
        return {"has_data": False, "keywords_analyzed": 0, "unique_pages": 0, "keywords": []}

    profile = _get_account_profile(aid)

    # Build keyword list from GAQL
    raw_keywords = []
    for row in gaql_rows:
        kw = row.get("adGroupCriterion", {})
        kw_text = kw.get("keyword", {}).get("text", "")
        kw_match = kw.get("keyword", {}).get("matchType", "")
        final_urls = kw.get("finalUrls") or []
        url = final_urls[0] if final_urls else None
        lp_exp = kw.get("qualityInfo", {}).get("landingPageExperience", "")
        metrics = row.get("metrics", {})
        campaign_name = row.get("campaign", {}).get("name", "")
        raw_keywords.append({
            "keyword": kw_text,
            "match_type": kw_match,
            "url": url,
            "qs_lp_score": lp_exp,
            "campaign_name": campaign_name,
            "impressions": int(metrics.get("impressions", 0) or 0),
            "clicks": int(metrics.get("clicks", 0) or 0),
            "cost": round((int(metrics.get("costMicros", 0) or 0)) / 1_000_000, 2),
            "conversions": float(metrics.get("conversions", 0) or 0),
        })

    # Deduplicate URLs — analyze each unique URL once
    url_cache: dict = {}
    unique_urls = list({kw["url"] for kw in raw_keywords if kw["url"]})

    for i, url in enumerate(unique_urls):
        if i > 0:
            time.sleep(1.2)  # PSI rate limit
        content = _fetch_lp_content(url)
        psi = _fetch_pagespeed(url)
        url_cache[url] = {"content": content, "pagespeed": psi}

    # Score each keyword
    result_keywords = []
    for kw in raw_keywords:
        url = kw["url"]
        cached = url_cache.get(url, {})
        content = cached.get("content", {})
        pagespeed = cached.get("pagespeed", {})

        issues = _lp_issues(kw["keyword"], content, pagespeed, profile, kw["qs_lp_score"])
        critical_count = sum(1 for i in issues if i["severity"] == "critical")
        warning_count = sum(1 for i in issues if i["severity"] == "warning")
        composite = max(0, 100 - (critical_count * 25 + warning_count * 10))

        url_hash = hashlib.md5((url or "").encode()).hexdigest()[:12]

        result_keywords.append({
            "keyword": kw["keyword"],
            "match_type": kw["match_type"],
            "url": url,
            "url_hash": url_hash,
            "campaign_name": kw["campaign_name"],
            "impressions": kw["impressions"],
            "cost": kw["cost"],
            "conversions": kw["conversions"],
            "qs_lp_score": kw["qs_lp_score"],
            "performance_score": pagespeed.get("performance_score"),
            "speed_grade": pagespeed.get("speed_grade", "unknown"),
            "lcp": pagespeed.get("lcp", ""),
            "fcp": pagespeed.get("fcp", ""),
            "h1": content.get("h1", ""),
            "page_title": content.get("title", ""),
            "has_phone": content.get("has_phone", False),
            "has_form": content.get("has_form", False),
            "trust_signal_count": content.get("trust_signal_count", 0),
            "fetch_ok": content.get("fetch_ok", False),
            "issues": issues,
            "composite_score": composite,
            "grade": _grade(composite),
        })

    result_keywords.sort(key=lambda x: x["composite_score"])

    critical_total = sum(1 for kw in result_keywords for i in kw["issues"] if i["severity"] == "critical")
    slow_total = sum(1 for kw in result_keywords if (kw.get("performance_score") or 101) < 50)
    scores = [kw["composite_score"] for kw in result_keywords]
    avg_score = round(sum(scores) / len(scores)) if scores else 0

    return {
        "has_data": True,
        "keywords_analyzed": len(result_keywords),
        "unique_pages": len(unique_urls),
        "avg_score": avg_score,
        "critical_total": critical_total,
        "slow_total": slow_total,
        "keywords": result_keywords,
    }

# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@landing_page_bp.get("/", endpoint="landing_pages_index")
@login_required
def landing_pages_page():
    aid = current_account_id()
    return render_template("google/landing_pages.html", aid=aid)


@landing_page_bp.get("/data.json", endpoint="landing_pages_data")
@login_required
def landing_pages_data():
    aid = current_account_id()
    try:
        data = analyze_landing_pages(aid)
    except Exception as exc:
        current_app.logger.exception("landing page analysis error")
        return jsonify({"has_data": False, "error": str(exc), "keywords": []}), 500
    return jsonify(data)


@landing_page_bp.post("/refresh/<url_hash>", endpoint="landing_pages_refresh")
@login_required
def landing_pages_refresh(url_hash: str):
    """Re-analyze a single URL identified by its md5 hash prefix."""
    aid = current_account_id()
    # We re-run the full analysis but callers can filter by url_hash client-side
    # For simplicity return the matching keyword entry
    try:
        data = analyze_landing_pages(aid)
        for kw in data.get("keywords", []):
            if kw.get("url_hash") == url_hash:
                return jsonify(kw)
        return jsonify({"error": "URL not found"}), 404
    except Exception as exc:
        current_app.logger.exception("landing page refresh error")
        return jsonify({"error": str(exc)}), 500
