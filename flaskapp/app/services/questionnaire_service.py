"""Universal questionnaire service — works across all tools."""
from __future__ import annotations
import json, secrets
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from flask import current_app


GENERAL_ONBOARDING = [
    {"id": "business_name", "question": "What is your business name?", "type": "text",
     "placeholder": "e.g. Acme Plumbing Co.", "required": True, "profile_field": "business_name"},
    {"id": "industry", "question": "What industry are you in?", "type": "select",
     "options": ["Home Services (plumbing, HVAC, roofing…)", "Healthcare / Medical",
                 "Legal", "Real Estate", "Restaurants / Food", "Retail / E-commerce",
                 "Professional Services", "Automotive", "Education",
                 "Technology / SaaS", "Fitness / Wellness", "Financial Services", "Other"],
     "required": True, "profile_field": "industry"},
    {"id": "business_type", "question": "How do you reach your customers?", "type": "select",
     "options": ["Local — I serve customers in my city/region",
                 "National — I serve customers across the country",
                 "E-commerce — I sell products online",
                 "SaaS / Software — I offer a digital product"],
     "required": True, "profile_field": "business_type"},
    {"id": "primary_services", "question": "List your top 3–5 services or products (one per line).",
     "type": "textarea", "placeholder": "Emergency plumbing\nWater heater installation\nDrain cleaning",
     "required": True, "profile_field": "primary_services"},
    {"id": "primary_goal", "question": "What is the #1 goal of your advertising?", "type": "select",
     "options": ["Get more phone calls", "Get more form/lead submissions",
                 "Drive store visits", "Sell products online", "Build brand awareness"],
     "required": True, "profile_field": "primary_goal"},
    {"id": "avg_job_value", "question": "What is your average job or order value?", "type": "text",
     "placeholder": "e.g. $450", "required": False, "profile_field": "avg_job_value"},
    {"id": "target_audience", "question": "Who is your ideal customer?", "type": "textarea",
     "placeholder": "e.g. Homeowners aged 35–65 in suburban areas with income $75k+",
     "required": True, "profile_field": "target_audience"},
    {"id": "top_competitors", "question": "Who are your top 2–3 competitors? (names or websites)",
     "type": "textarea", "placeholder": "competitor1.com\nCompetitor Two Plumbing",
     "required": False, "profile_field": "top_competitors"},
    {"id": "unique_value_prop", "question": "What makes you better than your competitors?",
     "type": "textarea", "placeholder": "e.g. Same-day service, 10-year warranty, locally owned",
     "required": True, "profile_field": "unique_value_prop"},
    {"id": "seed_keywords", "question": "What keywords should your ads show up for?",
     "type": "textarea", "placeholder": "emergency plumber\nwater heater repair\nplumber near me",
     "required": False, "profile_field": "seed_keywords"},
    {"id": "content_tone", "question": "What tone should your ads and content use?", "type": "select",
     "options": ["Professional & trustworthy", "Friendly & conversational",
                 "Urgent & direct", "Expert & authoritative", "Local & community-focused"],
     "required": False, "profile_field": "content_tone"},
]

TOOL_QUESTIONS: Dict[str, Dict[str, List]] = {
    "google_ads": {
        "campaign_creation": [
            {"id": "monthly_budget", "question": "What is your monthly Google Ads budget?",
             "type": "text", "placeholder": "e.g. $1,500/month", "required": True,
             "profile_field": "monthly_budget"},
            {"id": "target_cpa", "question": "What is the most you'd pay for a qualified lead or call?",
             "type": "text", "placeholder": "e.g. $80 per lead", "required": False,
             "profile_field": "target_cpa"},
            {"id": "gads_negative_themes", "question": "Any search terms you never want to show up for?",
             "type": "textarea", "placeholder": "DIY, free, jobs, careers",
             "required": False, "profile_field": "gads_negative_themes"},
        ],
        "budget_opt": [
            {"id": "monthly_budget", "question": "Has your monthly budget changed recently?",
             "type": "text", "placeholder": "Current monthly budget in $", "required": True,
             "profile_field": "monthly_budget"},
            {"id": "gads_seasonal_peaks", "question": "What months are your busiest? (e.g. May–September)",
             "type": "text", "placeholder": "e.g. April through September",
             "required": False, "profile_field": "gads_seasonal_peaks"},
        ],
        "keyword_strategy": [
            {"id": "seed_keywords", "question": "What services do you most want to grow right now?",
             "type": "textarea", "placeholder": "One service per line",
             "required": True, "profile_field": "seed_keywords"},
            {"id": "gads_negative_themes", "question": "Any types of jobs you don't want?",
             "type": "textarea", "placeholder": "e.g. commercial only, no repairs under $200",
             "required": False, "profile_field": "gads_negative_themes"},
        ],
    },
    "fbads": {
        "campaign_creation": [
            {"id": "fb_audience_age_min", "question": "What is the minimum age of your ideal customer?",
             "type": "text", "placeholder": "e.g. 30", "required": False,
             "profile_field": "fb_audience_age_min"},
            {"id": "fb_creative_style", "question": "What type of ad creative works best for you?",
             "type": "select",
             "options": ["Before & after photos", "Team / crew on the job",
                         "Customer testimonial", "Special offer / discount", "Not sure yet"],
             "required": False, "profile_field": "fb_creative_style"},
            {"id": "fb_offer_type", "question": "What offer will you lead with?", "type": "select",
             "options": ["Free estimate / consultation", "Seasonal discount",
                         "Limited-time promotion", "No special offer — just awareness"],
             "required": True, "profile_field": "fb_offer_type"},
            {"id": "fb_funnel_goal", "question": "What do you want people to do when they see your ad?",
             "type": "select",
             "options": ["Call or text us immediately", "Fill out a contact form",
                         "Visit our website and learn more", "Follow us / build awareness"],
             "required": True, "profile_field": "fb_funnel_goal"},
        ],
        "audience_opt": [
            {"id": "target_audience",
             "question": "Has your target customer changed? Describe who you want to reach.",
             "type": "textarea", "placeholder": "e.g. Homeowners aged 35–65, suburban, income $75k+",
             "required": True, "profile_field": "target_audience"},
        ],
    },
    "gmb": {
        "review_response": [
            {"id": "content_tone", "question": "How should we sound when responding to reviews?",
             "type": "select",
             "options": ["Warm and personal", "Professional and formal",
                         "Friendly and casual", "Brief and to the point"],
             "required": True, "profile_field": "content_tone"},
            {"id": "gmb_response_time", "question": "How quickly do you typically respond to customers?",
             "type": "select",
             "options": ["Same day", "Within 24 hours", "Within a few days", "As soon as possible"],
             "required": False, "profile_field": "gmb_response_time"},
        ],
        "post_creation": [
            {"id": "primary_services", "question": "Which service should we highlight in this post?",
             "type": "textarea", "placeholder": "One service or offer you want to promote right now",
             "required": True, "profile_field": "primary_services"},
            {"id": "gmb_attributes",
             "question": "Any special business attributes to mention? (optional)",
             "type": "textarea", "placeholder": "e.g. Veteran-owned, women-led, 20+ years experience",
             "required": False, "profile_field": "gmb_attributes"},
        ],
    },
    "glsa": {
        "bid_opt": [
            {"id": "lsa_avg_response_minutes",
             "question": "How quickly do you respond to new leads (in minutes)?",
             "type": "text", "placeholder": "e.g. 15", "required": True,
             "profile_field": "lsa_avg_response_minutes"},
            {"id": "target_cpa", "question": "What is the most you'd pay per verified lead?",
             "type": "text", "placeholder": "e.g. $65", "required": False,
             "profile_field": "target_cpa"},
        ],
        "profile_opt": [
            {"id": "lsa_license_numbers", "question": "What are your license number(s)?",
             "type": "textarea", "placeholder": "One per line, include state if relevant",
             "required": False, "profile_field": "lsa_license_numbers"},
            {"id": "primary_services", "question": "Which services do you want to rank for in LSA?",
             "type": "textarea", "placeholder": "One per line",
             "required": True, "profile_field": "primary_services"},
        ],
    },
    "seo": {
        "keyword_strategy": [
            {"id": "seed_keywords", "question": "What are the top services you want to rank for?",
             "type": "textarea", "placeholder": "One per line",
             "required": True, "profile_field": "seed_keywords"},
            {"id": "top_competitors",
             "question": "Which competitor websites rank above you that you want to beat?",
             "type": "textarea", "placeholder": "One URL per line",
             "required": False, "profile_field": "top_competitors"},
        ],
    },
    "general": {
        "onboarding": GENERAL_ONBOARDING,
    },
}

REQUIRED_FIELDS_BY_CONTEXT: Dict[str, List[str]] = {
    "campaign_creation":  ["business_name", "primary_services", "primary_goal", "target_audience"],
    "budget_opt":         ["monthly_budget", "primary_goal"],
    "keyword_strategy":   ["primary_services", "seed_keywords", "top_competitors"],
    "audience_opt":       ["target_audience", "primary_goal"],
    "fb_campaign":        ["primary_services", "fb_offer_type", "fb_funnel_goal"],
    "review_response":    ["business_name", "content_tone"],
    "post_creation":      ["business_name", "primary_services"],
    "bid_opt":            ["primary_services", "primary_goal"],
    "profile_opt":        ["primary_services"],
    "meta_opt":           ["business_name", "primary_services", "seed_keywords"],
    "page_creation":      ["business_name", "primary_services", "target_audience", "unique_value_prop"],
    "content_refresh":    ["business_name", "primary_services", "content_tone"],
    "onboarding":         ["business_name", "industry", "primary_services", "primary_goal"],
}


def get_or_create_profile(account_id: int) -> "AccountProfile":
    from app.models import AccountProfile
    AccountProfile.ensure_table()
    p = AccountProfile.query.filter_by(account_id=account_id).first()
    if not p:
        from app import db
        p = AccountProfile(account_id=account_id)
        db.session.add(p)
        db.session.commit()
    return p


def missing_profile_fields(account_id: int, context_type: str) -> List[str]:
    required = REQUIRED_FIELDS_BY_CONTEXT.get(context_type, [])
    if not required:
        return []
    try:
        profile = get_or_create_profile(account_id)
        return [f for f in required if not getattr(profile, f, None)]
    except Exception:
        return []


def needs_questionnaire_before(context_type: str, account_id: int) -> bool:
    return bool(missing_profile_fields(account_id, context_type))


def _questions_for(tool: str, context_type: str) -> List[Dict]:
    tool_bank = TOOL_QUESTIONS.get(tool, {})
    questions = tool_bank.get(context_type, [])
    if not questions:
        questions = TOOL_QUESTIONS["general"].get("onboarding", GENERAL_ONBOARDING)
    return questions


def create_questionnaire(
    account_id: int,
    tool: str,
    context_type: str,
    email: Optional[str] = None,
    pending_action: Optional[str] = None,
    pending_action_data: Optional[Dict] = None,
) -> Optional["AccountQuestionnaire"]:
    from app.models import AccountQuestionnaire
    from app import db
    AccountQuestionnaire.ensure_table()

    questions = _questions_for(tool, context_type)
    q = AccountQuestionnaire(
        account_id=account_id,
        tool=tool,
        context_type=context_type,
        questions=json.dumps(questions),
        answers=json.dumps({}),
        token=secrets.token_urlsafe(48),
        status="pending",
        email_to=email,
        pending_action=pending_action,
        pending_action_data=json.dumps(pending_action_data) if pending_action_data else None,
    )
    db.session.add(q)
    db.session.commit()

    if email:
        try:
            send_questionnaire_email(q, email)
            q.email_sent_at = datetime.utcnow()
            db.session.commit()
        except Exception:
            current_app.logger.exception("Failed to send questionnaire email token=%s", q.token)

    return q


def save_answers(questionnaire_id: int, raw_answers: Dict[str, Any]) -> "AccountQuestionnaire":
    from app.models import AccountQuestionnaire
    from app import db
    q = AccountQuestionnaire.query.get(questionnaire_id)
    if not q:
        raise ValueError(f"Questionnaire {questionnaire_id} not found")

    q.answers = json.dumps(raw_answers)
    q.status = "answered"
    q.answered_at = datetime.utcnow()

    try:
        profile = get_or_create_profile(q.account_id)
        questions = json.loads(q.questions or "[]")
        for question in questions:
            field = question.get("profile_field")
            qid = question.get("id")
            if field and qid and qid in raw_answers:
                val = raw_answers[qid]
                if isinstance(val, list):
                    val = val[0] if val else ""
                transform = question.get("transform")
                if transform == "lines_to_list" and isinstance(val, str):
                    val = json.dumps([line.strip() for line in val.splitlines() if line.strip()])
                try:
                    setattr(profile, field, val)
                except Exception:
                    pass
        profile.updated_at = datetime.utcnow()
        db.session.commit()
    except Exception:
        current_app.logger.exception("Could not write answers back to AccountProfile")

    db.session.commit()
    return q


def send_questionnaire_email(questionnaire: "AccountQuestionnaire", to_email: str) -> None:
    from app.services.email_service import send_email
    from flask import url_for

    tool_labels = {
        "google_ads": "Google Ads",
        "fbads": "Facebook Ads",
        "gmb": "Google Business Profile",
        "glsa": "Local Services Ads",
        "seo": "SEO",
        "general": "your account",
    }
    tool_label = tool_labels.get(questionnaire.tool, "your account")

    try:
        link = url_for("account_bp.questionnaire_respond", token=questionnaire.token, _external=True)
    except Exception:
        link = "#"

    questions = json.loads(questionnaire.questions or "[]")
    preview_lines = "".join(
        f'<li style="margin-bottom:8px;color:#374151;">{q["question"]}</li>'
        for q in questions[:3]
    )
    if len(questions) > 3:
        preview_lines += f'<li style="color:#9ca3af;">…and {len(questions) - 3} more</li>'

    html = f"""<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f9fafb;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;">
<div style="max-width:500px;margin:40px auto;padding:0 16px;">
  <div style="background:#fff;border-radius:16px;border:1px solid #e5e7eb;padding:32px 24px;">
    <div style="width:48px;height:48px;background:#4f46e5;border-radius:12px;display:flex;align-items:center;justify-content:center;margin-bottom:20px;">
      <span style="color:#fff;font-weight:700;font-size:20px;">G</span>
    </div>
    <h1 style="font-size:22px;font-weight:700;color:#111827;margin:0 0 8px;">Quick questions about your business</h1>
    <p style="font-size:15px;color:#6b7280;margin:0 0 20px;">
      To optimize your {tool_label} effectively, we need a few details about your business. Takes about 2 minutes.
    </p>
    <ul style="padding-left:20px;margin:0 0 24px;font-size:14px;">
      {preview_lines}
    </ul>
    <a href="{link}" style="display:block;background:#4f46e5;color:#fff;text-align:center;padding:16px;border-radius:12px;font-weight:700;font-size:16px;text-decoration:none;">
      Answer Questions &rarr;
    </a>
    <p style="font-size:12px;color:#9ca3af;text-align:center;margin-top:16px;">
      No login required. Link expires in 7 days.
    </p>
  </div>
</div>
</body></html>"""

    send_email(
        to=to_email,
        subject=f"Quick questions to optimize your {tool_label}",
        html_body=html,
        text_body=f"Answer questions about your business to optimize your {tool_label}: {link}",
    )


ADMIN_ALERT_CONTEXTS = {
    "profile_incomplete": "Business profile is incomplete — AI optimizations may be generic",
    "questionnaire_unanswered": "Questionnaire sent but not answered after 3 days",
    "optimization_blocked": "AI optimization was blocked waiting for business info",
    "anomaly_spend_spike": "Ad spend is significantly above normal — review recommended",
    "anomaly_no_conversions": "No conversions recorded in the past 7 days",
    "anomaly_quality_drop": "Quality score or performance metric dropped significantly",
}


def alert_admin(
    account_id: int,
    alert_type: str,
    detail: str = "",
    tool: str = "",
) -> None:
    try:
        import os
        admin_email = (
            os.getenv("ADMIN_ALERT_EMAIL")
            or os.getenv("ADMIN_EMAIL")
            or os.getenv("MAIL_DEFAULT_SENDER")
        )
        if not admin_email:
            current_app.logger.warning("alert_admin: no ADMIN_ALERT_EMAIL configured")
            return

        from app.services.email_service import send_email

        label = ADMIN_ALERT_CONTEXTS.get(alert_type, alert_type)
        subject = f"[Grittie Alert] {label} — Account {account_id}"

        html = f"""<!doctype html>
<html><body style="font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;padding:24px;max-width:600px;margin:0 auto;">
  <h2 style="color:#dc2626;">&#9888; {label}</h2>
  <table style="border-collapse:collapse;width:100%;font-size:14px;">
    <tr><td style="padding:6px 12px;background:#f9fafb;border:1px solid #e5e7eb;font-weight:600;">Account ID</td>
        <td style="padding:6px 12px;border:1px solid #e5e7eb;">{account_id}</td></tr>
    <tr><td style="padding:6px 12px;background:#f9fafb;border:1px solid #e5e7eb;font-weight:600;">Tool</td>
        <td style="padding:6px 12px;border:1px solid #e5e7eb;">{tool or "—"}</td></tr>
    <tr><td style="padding:6px 12px;background:#f9fafb;border:1px solid #e5e7eb;font-weight:600;">Alert type</td>
        <td style="padding:6px 12px;border:1px solid #e5e7eb;">{alert_type}</td></tr>
    <tr><td style="padding:6px 12px;background:#f9fafb;border:1px solid #e5e7eb;font-weight:600;">Detail</td>
        <td style="padding:6px 12px;border:1px solid #e5e7eb;">{detail or "—"}</td></tr>
    <tr><td style="padding:6px 12px;background:#f9fafb;border:1px solid #e5e7eb;font-weight:600;">Time (UTC)</td>
        <td style="padding:6px 12px;border:1px solid #e5e7eb;">{datetime.utcnow().strftime("%Y-%m-%d %H:%M")}</td></tr>
  </table>
</body></html>"""

        send_email(to=admin_email, subject=subject, html_body=html)
    except Exception:
        current_app.logger.exception("alert_admin failed for account %s alert %s", account_id, alert_type)


def check_and_alert_stale_questionnaires() -> None:
    try:
        from app.models import AccountQuestionnaire
        AccountQuestionnaire.ensure_table()
        cutoff = datetime.utcnow() - timedelta(days=3)
        stale = AccountQuestionnaire.query.filter(
            AccountQuestionnaire.status == "pending",
            AccountQuestionnaire.email_sent_at.isnot(None),
            AccountQuestionnaire.email_sent_at <= cutoff,
        ).all()
        for q in stale:
            alert_admin(
                account_id=q.account_id,
                alert_type="questionnaire_unanswered",
                detail=f"Token {q.token[:8]}… | Tool: {q.tool} | Context: {q.context_type} | Sent: {q.email_sent_at}",
                tool=q.tool,
            )
    except Exception:
        current_app.logger.exception("check_and_alert_stale_questionnaires failed")
