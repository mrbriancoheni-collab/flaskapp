# app/services/wp_questionnaire_service.py
"""
Rolling questionnaire system for WordPress SEO optimization.

Generates contextual questions before each AI optimization run,
sends them via email (token link, no login required), and stores
answers back into WPSiteProfile + WPQuestionnaire.
"""
from __future__ import annotations

import secrets
from datetime import datetime
from typing import Any, Dict, List, Optional

from flask import current_app, url_for


# ---------------------------------------------------------------------------
# Question banks by context type
# ---------------------------------------------------------------------------

ONBOARDING_QUESTIONS = [
    {
        "id": "business_name",
        "question": "What is your business name?",
        "type": "text",
        "placeholder": "e.g. Acme Plumbing Co.",
        "required": True,
        "profile_field": "business_name",
    },
    {
        "id": "industry",
        "question": "What industry are you in?",
        "type": "select",
        "options": [
            "Home Services (plumbing, HVAC, roofing…)",
            "Healthcare / Medical",
            "Legal",
            "Real Estate",
            "Restaurants / Food",
            "Retail / E-commerce",
            "Professional Services",
            "Automotive",
            "Education",
            "Technology / SaaS",
            "Fitness / Wellness",
            "Financial Services",
            "Other",
        ],
        "required": True,
        "profile_field": "industry",
    },
    {
        "id": "business_type",
        "question": "How do you reach your customers?",
        "type": "select",
        "options": [
            "Local — I serve customers in my city/region",
            "National — I serve customers across the country",
            "E-commerce — I sell products online",
            "SaaS / Software — I offer a digital product",
        ],
        "required": True,
        "profile_field": "business_type",
    },
    {
        "id": "primary_services",
        "question": "List your top 3–5 services or products (one per line).",
        "type": "textarea",
        "placeholder": "Emergency plumbing\nWater heater installation\nDrain cleaning",
        "required": True,
        "profile_field": "primary_services",
        "transform": "lines_to_list",
    },
    {
        "id": "city",
        "question": "What city and state are you based in? (Local businesses only)",
        "type": "text",
        "placeholder": "e.g. Austin, TX",
        "required": False,
        "profile_field": "city",
        "condition": {"field": "business_type", "value": "Local"},
    },
    {
        "id": "target_audience",
        "question": "Describe your ideal customer in 1–2 sentences.",
        "type": "textarea",
        "placeholder": "Homeowners aged 35–60 in the suburbs who need fast, reliable repairs.",
        "required": True,
        "profile_field": "target_audience",
    },
    {
        "id": "primary_goal",
        "question": "What is the #1 thing you want your website to do?",
        "type": "select",
        "options": [
            "Generate phone calls / leads",
            "Drive online sales / purchases",
            "Build brand awareness",
            "Drive traffic to a physical location",
            "Get email sign-ups",
        ],
        "required": True,
        "profile_field": "primary_goal",
    },
    {
        "id": "unique_value_prop",
        "question": "What makes you better than your competitors? (1–2 sentences)",
        "type": "textarea",
        "placeholder": "We offer same-day service with a 1-year parts & labor guarantee.",
        "required": True,
        "profile_field": "unique_value_prop",
    },
    {
        "id": "top_competitors",
        "question": "List your 2–3 biggest competitors (business name or website, one per line).",
        "type": "textarea",
        "placeholder": "BestPlumbers.com\nCityWideHVAC",
        "required": False,
        "profile_field": "top_competitors",
        "transform": "lines_to_list",
    },
    {
        "id": "seed_keywords",
        "question": "What search terms do you most want to rank for? (one per line, leave blank if unsure)",
        "type": "textarea",
        "placeholder": "emergency plumber Austin\nwater heater replacement cost",
        "required": False,
        "profile_field": "seed_keywords",
        "transform": "lines_to_list",
    },
    {
        "id": "content_tone",
        "question": "How should your content sound?",
        "type": "select",
        "options": [
            "Professional & authoritative",
            "Friendly & approachable",
            "Casual & conversational",
            "Technical & detailed",
        ],
        "required": True,
        "profile_field": "content_tone",
    },
]

CONTEXT_QUESTIONS: Dict[str, List[Dict]] = {
    "meta_opt": [
        {
            "id": "page_purpose",
            "question": "What is the main purpose of this page? What should a visitor do after reading it?",
            "type": "textarea",
            "required": True,
        },
        {
            "id": "primary_keyword",
            "question": "What is the #1 keyword you want this page to rank for?",
            "type": "text",
            "required": True,
        },
    ],
    "page_creation": [
        {
            "id": "page_topic",
            "question": "What should this new page be about?",
            "type": "text",
            "required": True,
        },
        {
            "id": "page_goal",
            "question": "What do you want visitors to do on this page?",
            "type": "select",
            "options": ["Call us", "Fill out a form", "Buy a product", "Read and share", "Sign up"],
            "required": True,
        },
        {
            "id": "key_points",
            "question": "What 3–5 key points must this page cover?",
            "type": "textarea",
            "required": False,
        },
    ],
    "content_refresh": [
        {
            "id": "has_changed",
            "question": "Has anything about this service, pricing, or process changed since this page was written?",
            "type": "yesno",
            "required": True,
        },
        {
            "id": "what_changed",
            "question": "What changed? (optional — helps us update the content accurately)",
            "type": "textarea",
            "required": False,
        },
    ],
    "keyword_strategy": [
        {
            "id": "priority_topics",
            "question": "What topics or services are you NOT ranking for yet that you really want to?",
            "type": "textarea",
            "required": True,
        },
        {
            "id": "seasonal",
            "question": "Do you have seasonal services or promotions we should factor in?",
            "type": "yesno",
            "required": False,
        },
        {
            "id": "seasonal_detail",
            "question": "What are those seasonal services / promotions?",
            "type": "textarea",
            "required": False,
        },
    ],
}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def get_or_create_profile(site_id: int, account_id: Optional[int] = None):
    """Return the WPSiteProfile for a site, creating it if absent."""
    from app.models_wp import WPSiteProfile
    from app import db
    profile = WPSiteProfile.query.filter_by(site_id=site_id).first()
    if not profile:
        profile = WPSiteProfile(site_id=site_id, account_id=account_id, completeness_pct=0)
        db.session.add(profile)
        db.session.commit()
    return profile


def missing_profile_fields(site_id: int) -> List[str]:
    """Return list of required profile field ids that are still empty."""
    from app.models_wp import WPSiteProfile
    profile = WPSiteProfile.query.filter_by(site_id=site_id).first()
    if not profile:
        return [q["id"] for q in ONBOARDING_QUESTIONS if q.get("required")]

    missing = []
    for q in ONBOARDING_QUESTIONS:
        if not q.get("required"):
            continue
        field = q.get("profile_field")
        if field and not getattr(profile, field, None):
            missing.append(q["id"])
    return missing


def create_questionnaire(
    site_id: int,
    account_id: Optional[int],
    context_type: str,
    context_data: Optional[Dict] = None,
    email_to: Optional[str] = None,
    pending_action: Optional[str] = None,
    pending_action_data: Optional[Dict] = None,
):
    """
    Create and optionally send a questionnaire.

    If context_type == 'onboarding', uses only the missing onboarding questions.
    Otherwise uses CONTEXT_QUESTIONS[context_type] plus any critical missing profile gaps.
    """
    from app.models_wp import WPQuestionnaire
    from app import db

    if context_type == "onboarding":
        missing = missing_profile_fields(site_id)
        questions = [q for q in ONBOARDING_QUESTIONS if q["id"] in missing]
    else:
        questions = list(CONTEXT_QUESTIONS.get(context_type, []))
        # Prepend critical profile gaps (max 2) so we fill the profile as we go
        critical = ["business_name", "primary_services", "primary_goal", "target_audience"]
        missing = missing_profile_fields(site_id)
        gaps = [q for q in ONBOARDING_QUESTIONS if q["id"] in missing and q["id"] in critical][:2]
        questions = gaps + questions

    if not questions:
        return None

    token = secrets.token_urlsafe(32)
    q = WPQuestionnaire(
        site_id=site_id,
        account_id=account_id,
        context_type=context_type,
        context_data=context_data or {},
        questions=questions,
        answers={},
        status="pending",
        token=token,
        email_to=email_to,
        pending_action=pending_action,
        pending_action_data=pending_action_data or {},
    )
    db.session.add(q)
    db.session.commit()

    if email_to:
        sent = send_questionnaire_email(q, email_to)
        if sent:
            q.status = "sent"
            q.email_sent_at = datetime.utcnow()
            db.session.commit()

    return q


def save_answers(questionnaire_id: int, raw_answers: Dict[str, Any]) -> bool:
    """
    Save answers from the response form, write back to WPSiteProfile,
    and mark questionnaire complete/partial.
    """
    from app.models_wp import WPQuestionnaire, WPSiteProfile
    from app import db

    q = WPQuestionnaire.query.get(questionnaire_id)
    if not q:
        return False

    answers = dict(q.answers or {})
    answers.update({k: v for k, v in raw_answers.items() if v})
    q.answers = answers

    # Write back to profile
    profile = get_or_create_profile(q.site_id, q.account_id)
    for question in (q.questions or []):
        qid = question["id"]
        if qid not in answers:
            continue
        field = question.get("profile_field")
        value = answers[qid]
        transform = question.get("transform")
        if transform == "lines_to_list":
            value = [line.strip() for line in str(value).splitlines() if line.strip()]
        if field:
            setattr(profile, field, value)

    profile.compute_completeness()

    # Determine status
    required_ids = {quest["id"] for quest in (q.questions or []) if quest.get("required")}
    answered_required = required_ids.issubset(answers.keys())
    q.status = "complete" if answered_required else "partial"
    q.answered_at = datetime.utcnow()

    db.session.commit()
    return True


def send_questionnaire_email(questionnaire, to_email: str) -> bool:
    """Send the questionnaire as a mobile-friendly email."""
    from app.services.email_service import send_email

    try:
        response_url = url_for(
            "wp_bp.questionnaire_respond",
            token=questionnaire.token,
            _external=True,
        )
    except Exception:
        return False

    label_map = {
        "onboarding": "your business profile",
        "meta_opt": "page optimization",
        "page_creation": "creating a new page",
        "content_refresh": "refreshing your content",
        "keyword_strategy": "your keyword strategy",
    }
    label = label_map.get(questionnaire.context_type, "SEO optimization")
    n = len([q for q in (questionnaire.questions or []) if q.get("required")])

    subject = f"Quick questions about {label} — {n} question{'s' if n != 1 else ''}"

    questions_html = ""
    for i, q in enumerate(questionnaire.questions or [], 1):
        questions_html += f"""
        <tr>
          <td style="padding:8px 0 4px; color:#6b7280; font-size:13px;">Question {i} of {len(questionnaire.questions)}</td>
        </tr>
        <tr>
          <td style="padding:0 0 20px; color:#111827; font-size:16px; font-weight:600; line-height:1.5;">
            {q['question']}
          </td>
        </tr>"""

    html_body = f"""
<!DOCTYPE html>
<html>
<head><meta name="viewport" content="width=device-width,initial-scale=1"></head>
<body style="margin:0;padding:0;background:#f9fafb;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;">
  <table width="100%" cellpadding="0" cellspacing="0">
    <tr><td align="center" style="padding:32px 16px;">
      <table width="100%" style="max-width:520px;background:#fff;border-radius:16px;border:1px solid #e5e7eb;">
        <tr>
          <td style="padding:28px 28px 20px;">
            <p style="margin:0 0 4px;font-size:13px;color:#6b7280;text-transform:uppercase;letter-spacing:.05em;font-weight:600;">SEO Optimization</p>
            <h1 style="margin:0 0 8px;font-size:22px;font-weight:700;color:#111827;">We have a few quick questions</h1>
            <p style="margin:0 0 24px;font-size:15px;color:#4b5563;line-height:1.6;">
              To optimize your site for <strong>{label}</strong>, we need a bit more info.
              It takes about 2 minutes to answer.
            </p>
            <table width="100%" cellpadding="0" cellspacing="0">
              {questions_html}
            </table>
            <a href="{response_url}"
               style="display:block;text-align:center;background:#4f46e5;color:#fff;font-size:16px;font-weight:700;
                      padding:16px 24px;border-radius:12px;text-decoration:none;margin-top:4px;">
              Answer Questions →
            </a>
            <p style="margin:16px 0 0;font-size:12px;color:#9ca3af;text-align:center;">
              Tap the button above — no password needed.
            </p>
          </td>
        </tr>
      </table>
    </td></tr>
  </table>
</body>
</html>"""

    text_body = f"We have {n} quick question(s) about {label}.\n\nAnswer here: {response_url}"

    return send_email(to=to_email, subject=subject, html_body=html_body, text_body=text_body)


def needs_questionnaire_before(context_type: str, site_id: int) -> bool:
    """
    Return True if profile gaps exist that would block a quality optimization
    for the given context_type.
    """
    missing = missing_profile_fields(site_id)
    critical_always = {"business_name", "primary_services", "primary_goal", "target_audience"}
    critical_for_context = {
        "meta_opt": {"unique_value_prop"},
        "page_creation": {"content_tone"},
        "content_refresh": set(),
        "keyword_strategy": {"seed_keywords", "top_competitors"},
    }
    required = critical_always | critical_for_context.get(context_type, set())
    return bool(required & set(missing))
