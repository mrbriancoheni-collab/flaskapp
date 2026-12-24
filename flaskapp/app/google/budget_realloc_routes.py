import json
import math
import os
from datetime import date, timedelta

import requests
from flask import Blueprint, current_app, jsonify, render_template, request
from flask_login import login_required
from sqlalchemy import text

from app import db
from app.auth.utils import current_account_id
from app.services.issue_tracker import upsert_issue, resolve_issue

budget_realloc_bp = Blueprint("budget_realloc_bp", __name__, url_prefix="/account/google/ads/budget-optimizer")

CAMPAIGN_PERF_QUERY = """
SELECT
  campaign.id,
  campaign.name,
  campaign.status,
  campaign.advertising_channel_type,
  campaign_budget.amount_micros,
  metrics.cost_micros,
  metrics.conversions,
  metrics.clicks,
  metrics.impressions,
  metrics.search_impression_share,
  metrics.search_budget_lost_impression_share
FROM campaign
WHERE segments.date DURING LAST_30_DAYS
  AND campaign.status = 'ENABLED'
"""


def _get_gads_creds(aid):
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


def _gaql(aid, query):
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
    r = requests.post(url, headers=hdrs, json={"query": query}, timeout=30)
    if not r.ok:
        return []
    rows = []
    for batch in r.json():
        rows.extend(batch.get("results", []))
    return rows


def _fallback_from_db(aid):
    """Fallback: aggregate gads_stats_daily + ads_campaigns."""
    end = date.today()
    start = end - timedelta(days=30)
    rows = db.session.execute(
        text("""
            SELECT c.id, c.name, c.status, c.daily_budget,
                   COALESCE(SUM(s.cost_micros), 0) AS cost_micros,
                   COALESCE(SUM(s.conversions), 0) AS conversions,
                   COALESCE(SUM(s.clicks), 0) AS clicks,
                   COALESCE(SUM(s.impressions), 0) AS impressions
            FROM ads_campaigns c
            LEFT JOIN gads_stats_daily s
                   ON s.entity_id = c.id AND s.entity_type = 'campaign'
                   AND s.date BETWEEN :start AND :end
            WHERE c.account_id = :aid AND c.status = 'ENABLED'
            GROUP BY c.id, c.name, c.status, c.daily_budget
        """),
        {"aid": aid, "start": start, "end": end},
    ).mappings().all()
    campaigns = []
    for r in rows:
        campaigns.append({
            "id": r["id"],
            "name": r["name"],
            "daily_budget": float(r["daily_budget"] or 0),
            "cost_micros": int(r["cost_micros"] or 0),
            "conversions": float(r["conversions"] or 0),
            "clicks": int(r["clicks"] or 0),
            "impressions": int(r["impressions"] or 0),
            "budget_lost_is": 0.0,
            "source": "db",
        })
    return campaigns


def _parse_gaql_rows(rows):
    """Aggregate GAQL stream rows by campaign id."""
    agg = {}
    for row in rows:
        c = row.get("campaign", {})
        cb = row.get("campaignBudget", {})
        m = row.get("metrics", {})
        cid = c.get("id")
        if not cid:
            continue
        if cid not in agg:
            agg[cid] = {
                "id": cid,
                "name": c.get("name", ""),
                "daily_budget": int(cb.get("amountMicros", 0)) / 1_000_000,
                "cost_micros": 0,
                "conversions": 0.0,
                "clicks": 0,
                "impressions": 0,
                "budget_lost_is": 0.0,
                "source": "gaql",
            }
        agg[cid]["cost_micros"] += int(m.get("costMicros", 0))
        agg[cid]["conversions"] += float(m.get("conversions", 0))
        agg[cid]["clicks"] += int(m.get("clicks", 0))
        agg[cid]["impressions"] += int(m.get("impressions", 0))
        # impression share values are floats per row; average across segments
        blis = m.get("searchBudgetLostImpressionShare")
        if blis:
            agg[cid]["budget_lost_is"] = max(agg[cid]["budget_lost_is"], float(blis))
    return list(agg.values())


def _round_to_nearest_5(value):
    return max(5.0, round(value / 5) * 5)


def compute_budget_reallocation(aid: int) -> dict:
    gaql_rows = _gaql(aid, CAMPAIGN_PERF_QUERY)
    if gaql_rows:
        campaigns_raw = _parse_gaql_rows(gaql_rows)
    else:
        campaigns_raw = _fallback_from_db(aid)

    if not campaigns_raw:
        return {
            "has_data": False,
            "account_avg_cpa": None,
            "total_monthly_spend": 0.0,
            "campaigns": [],
            "reallocation_recs": [],
            "zombie_campaigns": [],
            "underfunded_winners": [],
            "total_estimated_gain": 0.0,
        }

    # Enrich each campaign
    campaigns = []
    for c in campaigns_raw:
        cost = c["cost_micros"] / 1_000_000
        conv = c["conversions"]
        clicks = c["clicks"]
        cpa = round(cost / conv, 2) if conv > 0 else None
        cr = round(conv / clicks * 100, 2) if clicks > 0 else None
        daily_budget = c["daily_budget"]
        avg_daily_spend = cost / 30
        budget_util = round(avg_daily_spend / daily_budget * 100, 1) if daily_budget > 0 else None
        campaigns.append({
            "id": c["id"],
            "name": c["name"],
            "daily_budget": round(daily_budget, 2),
            "cost": round(cost, 2),
            "conversions": round(conv, 1),
            "clicks": c["clicks"],
            "impressions": c["impressions"],
            "cpa": cpa,
            "conversion_rate": cr,
            "budget_utilization": budget_util,
            "is_budget_limited": c["budget_lost_is"] > 0.1,
            "budget_lost_is_pct": round(c["budget_lost_is"] * 100, 1),
            "efficiency_tier": "no_data",
            "source": c.get("source", "db"),
        })

    # Compute account avg CPA
    total_cost = sum(c["cost"] for c in campaigns)
    total_conv = sum(c["conversions"] for c in campaigns)
    account_avg_cpa = round(total_cost / total_conv, 2) if total_conv > 0 else None

    # Assign efficiency tiers based on CPA percentiles
    with_cpa = [c for c in campaigns if c["cpa"] is not None]
    if len(with_cpa) >= 3:
        sorted_cpa = sorted(with_cpa, key=lambda x: x["cpa"])
        n = len(sorted_cpa)
        low_cutoff = sorted_cpa[int(n * 0.3)]["cpa"]
        high_cutoff = sorted_cpa[int(n * 0.7)]["cpa"]
        for c in campaigns:
            if c["cpa"] is None:
                c["efficiency_tier"] = "no_data"
            elif c["cpa"] <= low_cutoff:
                c["efficiency_tier"] = "high"
            elif c["cpa"] >= high_cutoff:
                c["efficiency_tier"] = "low"
            else:
                c["efficiency_tier"] = "medium"
    elif with_cpa and account_avg_cpa:
        for c in campaigns:
            if c["cpa"] is None:
                c["efficiency_tier"] = "no_data"
            elif c["cpa"] < account_avg_cpa * 0.75:
                c["efficiency_tier"] = "high"
            elif c["cpa"] > account_avg_cpa * 1.5:
                c["efficiency_tier"] = "low"
            else:
                c["efficiency_tier"] = "medium"

    # Build reallocation recommendations
    reallocation_recs = []
    low_eff = [c for c in campaigns if c["efficiency_tier"] == "low" and c["cost"] > 200]
    high_eff = [c for c in campaigns if c["efficiency_tier"] == "high" and c["is_budget_limited"]]

    for loser in low_eff:
        for winner in high_eff:
            if loser["id"] == winner["id"]:
                continue
            # How much daily budget is the winner losing to budget constraints
            budget_lost_daily = winner["daily_budget"] * (winner["budget_lost_is_pct"] / 100) if winner["budget_lost_is_pct"] else winner["daily_budget"] * 0.15
            raw_transfer = min(loser["daily_budget"] * 0.3, budget_lost_daily)
            transfer_amount = _round_to_nearest_5(raw_transfer)
            if transfer_amount < 5:
                continue

            new_from = round(loser["daily_budget"] - transfer_amount, 2)
            new_to = round(winner["daily_budget"] + transfer_amount, 2)
            est_gain = round(transfer_amount * 30 / winner["cpa"], 1) if winner["cpa"] else 0

            cpa_ratio = round(loser["cpa"] / winner["cpa"], 1) if winner["cpa"] else None
            reasoning = (
                f"Move ${transfer_amount:.0f}/day: {loser['name']} costs ${loser['cpa']:.0f}/lead "
                f"vs {winner['name']} at ${winner['cpa']:.0f}/lead. "
                f"Same budget, {cpa_ratio}x more leads."
            ) if cpa_ratio else f"Move ${transfer_amount:.0f}/day from {loser['name']} to {winner['name']}."

            reallocation_recs.append({
                "from_campaign": {
                    "id": loser["id"], "name": loser["name"],
                    "daily_budget": loser["daily_budget"],
                    "cpa": loser["cpa"], "cost": loser["cost"],
                    "conversions": loser["conversions"],
                },
                "to_campaign": {
                    "id": winner["id"], "name": winner["name"],
                    "daily_budget": winner["daily_budget"],
                    "cpa": winner["cpa"], "cost": winner["cost"],
                    "conversions": winner["conversions"],
                    "budget_lost_is_pct": winner["budget_lost_is_pct"],
                },
                "transfer_amount": transfer_amount,
                "new_from_budget": new_from,
                "new_to_budget": new_to,
                "current_monthly_conversions": round(total_conv, 1),
                "estimated_gain": est_gain,
                "reasoning": reasoning,
            })

    reallocation_recs.sort(key=lambda x: x["estimated_gain"], reverse=True)
    total_estimated_gain = round(sum(r["estimated_gain"] for r in reallocation_recs), 1)

    # Zombie campaigns
    zombie_campaigns = []
    for c in campaigns:
        if c["cost"] > 50 and c["conversions"] == 0:
            zombie_campaigns.append({
                "id": c["id"], "name": c["name"],
                "cost": c["cost"], "conversions": 0,
                "clicks": c["clicks"],
                "reason": f"${c['cost']:.0f} spent in 30 days with 0 conversions.",
            })

    # Underfunded winners (high efficiency, budget limited, not already in reallocation recs)
    rec_winner_ids = {r["to_campaign"]["id"] for r in reallocation_recs}
    underfunded_winners = []
    for c in campaigns:
        if c["efficiency_tier"] == "high" and c["is_budget_limited"] and c["id"] not in rec_winner_ids:
            suggested_increase = _round_to_nearest_5(c["daily_budget"] * 0.3)
            underfunded_winners.append({
                "id": c["id"], "name": c["name"],
                "cpa": c["cpa"], "daily_budget": c["daily_budget"],
                "budget_lost_is_pct": c["budget_lost_is_pct"],
                "suggested_increase": suggested_increase,
            })

    return {
        "has_data": True,
        "account_avg_cpa": account_avg_cpa,
        "total_monthly_spend": round(total_cost, 2),
        "campaigns": campaigns,
        "reallocation_recs": reallocation_recs,
        "zombie_campaigns": zombie_campaigns,
        "underfunded_winners": underfunded_winners,
        "total_estimated_gain": total_estimated_gain,
    }


def _get_campaign_name(aid, campaign_id):
    row = db.session.execute(
        text("SELECT name FROM ads_campaigns WHERE id=:cid AND account_id=:aid LIMIT 1"),
        {"cid": campaign_id, "aid": aid},
    ).mappings().first()
    return row["name"] if row else str(campaign_id)


def _track_budget_issues(aid: int, analysis: dict) -> None:
    """Write zombie-campaign and reallocation issues to the command center."""
    try:
        zombies = analysis.get("zombie_campaigns", [])
        zombie_count = len(zombies)
        zombie_spend = sum(z.get("cost", 0) for z in zombies)
        if zombie_count > 0:
            upsert_issue(
                aid, source="budget", issue_type="zombie_campaigns",
                level="warning",
                title=f"{zombie_count} zombie campaign{'s' if zombie_count > 1 else ''} burning budget",
                body=(
                    f"{zombie_count} campaign{'s' if zombie_count > 1 else ''} spent "
                    f"${zombie_spend:,.0f} with zero conversions this month. "
                    "Pause or reallocate that budget to your best-performing campaigns."
                ),
                cta_label="Reallocate Budget", cta_url="/account/google/ads/budget-optimizer",
                metadata={"count": zombie_count, "spend": round(zombie_spend, 2),
                          "names": [z["name"] for z in zombies[:3]]},
            )
        else:
            resolve_issue(aid, source="budget", issue_type="zombie_campaigns")

        recs = analysis.get("reallocation_recs", [])
        if recs:
            gain = analysis.get("total_estimated_gain", 0)
            upsert_issue(
                aid, source="budget", issue_type="reallocation_opportunity",
                level="info",
                title=f"{len(recs)} budget reallocation{'s' if len(recs) > 1 else ''} could add {gain:.0f} leads/month",
                body=(
                    f"Shifting budget from low-efficiency to high-efficiency campaigns could "
                    f"generate approximately {gain:.0f} more leads per month at no extra spend."
                ),
                cta_label="See Recommendations", cta_url="/account/google/ads/budget-optimizer",
                metadata={"recs": len(recs), "estimated_gain": gain},
            )
        else:
            resolve_issue(aid, source="budget", issue_type="reallocation_opportunity")
    except Exception:
        current_app.logger.debug("budget_realloc: issue tracking skipped")


@budget_realloc_bp.get("/", endpoint="budget_optimizer_index")
@login_required
def budget_optimizer_page():
    aid = current_account_id()
    analysis = compute_budget_reallocation(aid)
    _track_budget_issues(aid, analysis)
    return render_template("google/budget_optimizer.html", analysis=analysis)


@budget_realloc_bp.get("/data.json", endpoint="budget_optimizer_json")
@login_required
def budget_optimizer_json():
    aid = current_account_id()
    analysis = compute_budget_reallocation(aid)
    _track_budget_issues(aid, analysis)
    return jsonify(analysis)


@budget_realloc_bp.post("/create-action", endpoint="budget_optimizer_create_action")
@login_required
def create_budget_action():
    aid = current_account_id()
    data = request.get_json(silent=True) or {}
    from_id = data.get("from_campaign_id")
    to_id = data.get("to_campaign_id")
    transfer = float(data.get("transfer_amount", 0))

    if not from_id or not to_id or transfer <= 0:
        return jsonify({"ok": False, "error": "Missing required fields"}), 400

    from_name = _get_campaign_name(aid, from_id)
    to_name = _get_campaign_name(aid, to_id)

    # Fetch current budgets
    from_budget_row = db.session.execute(
        text("SELECT daily_budget FROM ads_campaigns WHERE id=:cid AND account_id=:aid LIMIT 1"),
        {"cid": from_id, "aid": aid},
    ).mappings().first()
    to_budget_row = db.session.execute(
        text("SELECT daily_budget FROM ads_campaigns WHERE id=:cid AND account_id=:aid LIMIT 1"),
        {"cid": to_id, "aid": aid},
    ).mappings().first()

    if not from_budget_row or not to_budget_row:
        return jsonify({"ok": False, "error": "Campaign not found"}), 404

    new_from = round(float(from_budget_row["daily_budget"]) - transfer, 2)
    new_to = round(float(to_budget_row["daily_budget"]) + transfer, 2)

    reasoning = (
        f"Move ${transfer:.0f}/day from '{from_name}' to '{to_name}'. "
        f"New budgets: {from_name} ${new_from:.2f}/day, {to_name} ${new_to:.2f}/day."
    )

    result = db.session.execute(
        text("""
            INSERT INTO ai_actions (account_id, action_type, status, title, description, payload, potential_savings, created_at)
            VALUES (:aid, 'budget_reallocation', 'pending', :title, :desc, :payload, :savings, NOW())
        """),
        {
            "aid": aid,
            "title": f"Move ${transfer:.0f}/day from {from_name} to {to_name}",
            "desc": reasoning,
            "payload": json.dumps({
                "from_campaign_id": from_id,
                "to_campaign_id": to_id,
                "transfer_amount": transfer,
                "new_from_budget": new_from,
                "new_to_budget": new_to,
            }),
            "savings": transfer * 30,
        },
    )
    db.session.commit()
    return jsonify({"ok": True, "action_id": result.lastrowid})


@budget_realloc_bp.post("/pause-zombie", endpoint="budget_optimizer_pause_zombie")
@login_required
def pause_zombie():
    aid = current_account_id()
    data = request.get_json(silent=True) or {}
    campaign_id = data.get("campaign_id")
    if not campaign_id:
        return jsonify({"ok": False, "error": "campaign_id required"}), 400

    name = _get_campaign_name(aid, campaign_id)

    # Verify campaign belongs to account
    row = db.session.execute(
        text("SELECT id FROM ads_campaigns WHERE id=:cid AND account_id=:aid LIMIT 1"),
        {"cid": campaign_id, "aid": aid},
    ).mappings().first()
    if not row:
        return jsonify({"ok": False, "error": "Campaign not found"}), 404

    result = db.session.execute(
        text("""
            INSERT INTO ai_actions (account_id, action_type, status, title, description, payload, created_at)
            VALUES (:aid, 'pause_campaign', 'pending', :title, :desc, :payload, NOW())
        """),
        {
            "aid": aid,
            "title": f"Pause {name} — 0 conversions in 30 days",
            "desc": f"Campaign '{name}' has spent money in the last 30 days with zero conversions. Pausing it will stop the waste.",
            "payload": json.dumps({"campaign_id": campaign_id, "campaign_name": name}),
        },
    )
    db.session.commit()
    return jsonify({"ok": True, "action_id": result.lastrowid})
