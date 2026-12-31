"""
Command Center one-tap action endpoints.
Blueprint: cc_actions_bp, url_prefix /account/command-center/actions

Three safe, confirming actions that execute directly from the alert cards:
  POST /block-search-term  — add a campaign-level negative keyword
  POST /pause-campaign     — pause a zero-conversion campaign
  POST /draft-gmb-post     — create a GMB draft post

Preview helpers (GET) return the specific item to show in the confirm modal.
"""
from __future__ import annotations

import json
import requests
from flask import Blueprint, current_app, jsonify, request
from flask_login import login_required
from sqlalchemy import text

from app.auth.utils import current_account_id
from app.extensions import db

cc_actions_bp = Blueprint(
    "cc_actions_bp",
    __name__,
    url_prefix="/account/command-center/actions",
)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _resolve_gads(aid: int):
    """Return (customer_id, login_customer_id, access_token, base_url) or raise."""
    from app.google.utils_ads import resolve_ads_context, ads_headers, _get_ads_api_base
    ctx = resolve_ads_context(aid)
    cid = ctx.get("customer_id")
    if not cid:
        raise ValueError("No Google Ads customer ID configured — reconnect in Settings.")
    login_cid = ctx.get("login_customer_id")
    # Fetch access token from stored credentials
    row = db.session.execute(text(
        "SELECT access_token, credentials_json FROM google_oauth_tokens "
        "WHERE account_id = :aid AND product = 'ads' ORDER BY id DESC LIMIT 1"
    ), {"aid": aid}).fetchone()
    if not row:
        raise ValueError("Google Ads token not found — reconnect in Settings.")
    at = row[0]
    if not at:
        creds = json.loads(row[1] or "{}")
        at = creds.get("access_token") or creds.get("token")
    if not at:
        raise ValueError("Google Ads token expired — reconnect in Settings.")
    headers = ads_headers(at, login_cid)
    base = _get_ads_api_base()
    return cid, login_cid, headers, base


def _gmb_access_token(aid: int) -> str:
    """Return GMB access token using the same refresh pattern as gmb blueprint."""
    try:
        from app.gmb import _gbp_access_token_for
        at = _gbp_access_token_for(aid)
        if at:
            return at
    except ImportError:
        pass
    # Fallback: read raw from oauth tokens table
    row = db.session.execute(text(
        "SELECT access_token FROM google_oauth_tokens "
        "WHERE account_id = :aid AND product = 'gmb' ORDER BY id DESC LIMIT 1"
    ), {"aid": aid}).fetchone()
    if not row or not row[0]:
        raise ValueError("GMB token not found — reconnect Google Business Profile in Settings.")
    return row[0]


def _gmb_first_location(access_token: str):
    """Return (account_id_str, location_id_str) for the first GMB location."""
    try:
        from app.gmb import _gbp_list_first_location_name, _gbp_list_all_accounts_and_locations
    except ImportError:
        _gbp_list_first_location_name = None
        _gbp_list_all_accounts_and_locations = None

    # Try to get account + location using the all-accounts helper
    if _gbp_list_all_accounts_and_locations:
        try:
            accts = _gbp_list_all_accounts_and_locations(access_token)
            for acct in accts:
                locs = acct.get("locations") or []
                if locs:
                    acct_id = acct["account_name"].split("/")[-1]
                    loc_id = locs[0]["location_name"].split("/")[-1]
                    return acct_id, loc_id
        except Exception:
            pass

    # Fallback: get accounts then first location
    try:
        acc_resp = requests.get(
            "https://mybusinessaccountmanagement.googleapis.com/v1/accounts",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=(3, 15),
        )
        acc_resp.raise_for_status()
        accounts = acc_resp.json().get("accounts") or []
        if not accounts:
            raise ValueError("No Google Business accounts found.")
        account_name = accounts[0]["name"]  # 'accounts/XXXX'
        account_id_str = account_name.split("/")[-1]

        loc_resp = requests.get(
            f"https://mybusinessbusinessinformation.googleapis.com/v1/{account_name}/locations?pageSize=1",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=(3, 20),
        )
        loc_resp.raise_for_status()
        locs = loc_resp.json().get("locations") or []
        if not locs:
            raise ValueError("No Google Business locations found.")
        location_id_str = locs[0]["name"].split("/")[-1]
        return account_id_str, location_id_str
    except (requests.RequestException, KeyError, IndexError) as exc:
        raise ValueError(f"Could not fetch GMB location: {exc}") from exc


def _resolve_issue(aid: int, source: str, issue_type: str):
    try:
        from app.services.issue_tracker import resolve_issue
        resolve_issue(aid, source=source, issue_type=issue_type)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Preview helpers — return JSON describing what will be acted on
# ---------------------------------------------------------------------------

@cc_actions_bp.route("/top-wasted-term", methods=["GET"], endpoint="top_wasted_term")
@login_required
def top_wasted_term():
    """Return the worst wasted search term for the confirm modal."""
    aid = current_account_id()
    try:
        row = db.session.execute(text("""
            SELECT st.query, st.cost_micros / 1000000 AS spend,
                   st.campaign_id, c.external_id AS campaign_ext_id, c.name AS campaign_name
            FROM search_terms st
            JOIN ads_campaigns c ON c.id = st.campaign_id
            WHERE c.account_id = :aid
              AND st.conversions = 0
              AND st.added_as_negative = 0
              AND st.cost_micros > 5000000
            ORDER BY st.cost_micros DESC
            LIMIT 1
        """), {"aid": aid}).fetchone()
        if not row:
            return jsonify({"ok": False, "error": "No wasted terms found — things look clean."})
        return jsonify({
            "ok": True,
            "term": row[0],
            "spend": round(float(row[1]), 2),
            "campaign_id": str(row[2]),
            "campaign_ext_id": str(row[3]) if row[3] else None,
            "campaign_name": row[4],
        })
    except Exception as exc:
        current_app.logger.debug("top_wasted_term error: %s", exc)
        return jsonify({"ok": False, "error": "Could not load wasted term data."})


@cc_actions_bp.route("/top-zombie-campaign", methods=["GET"], endpoint="top_zombie_campaign")
@login_required
def top_zombie_campaign():
    """Return the worst zombie campaign for the confirm modal."""
    aid = current_account_id()
    try:
        import datetime as _dt
        since = (_dt.datetime.utcnow() - _dt.timedelta(days=30)).date()
        row = db.session.execute(text("""
            SELECT c.id, c.external_id, c.name,
                   SUM(d.cost_micros) / 1000000 AS spend
            FROM gads_stats_daily d
            JOIN ads_campaigns c ON c.id = d.entity_id
            WHERE c.account_id = :aid
              AND d.entity_type = 'campaign'
              AND d.date >= :since
            GROUP BY c.id, c.external_id, c.name
            HAVING SUM(d.cost_micros) > 5000000 AND SUM(d.conversions) = 0
            ORDER BY spend DESC
            LIMIT 1
        """), {"aid": aid, "since": since}).fetchone()
        if not row:
            return jsonify({"ok": False, "error": "No zero-conversion campaigns found."})
        return jsonify({
            "ok": True,
            "campaign_id": str(row[0]),
            "campaign_ext_id": str(row[1]) if row[1] else None,
            "campaign_name": row[2],
            "spend": round(float(row[3]), 2),
        })
    except Exception as exc:
        current_app.logger.debug("top_zombie_campaign error: %s", exc)
        return jsonify({"ok": False, "error": "Could not load campaign data."})


# ---------------------------------------------------------------------------
# Action endpoints
# ---------------------------------------------------------------------------

@cc_actions_bp.route("/block-search-term", methods=["POST"], endpoint="block_search_term")
@login_required
def block_search_term():
    """Add a search term as a campaign-level negative keyword."""
    aid = current_account_id()
    try:
        data = request.get_json(silent=True) or {}
        term = (data.get("term") or "").strip()
        campaign_ext_id = str(data.get("campaign_ext_id") or "").strip()
        if not term:
            return jsonify({"ok": False, "error": "No search term provided."}), 400

        cid, _, headers, base = _resolve_gads(aid)

        # Try campaign-level negative if we have the external campaign ID
        if campaign_ext_id:
            body = {"operations": [{"create": {
                "campaign": f"customers/{cid}/campaigns/{campaign_ext_id}",
                "negative": True,
                "keyword": {"text": term, "matchType": "BROAD"},
            }}]}
            resp = requests.post(
                f"{base}/customers/{cid}/campaignCriteria:mutate",
                headers=headers,
                json=body,
                timeout=20,
            )
            resp.raise_for_status()
        else:
            # No campaign ID available — add as account-level negative
            body = {"operations": [{"create": {
                "keyword": {"text": term, "matchType": "BROAD"},
                "negative": True,
            }}]}
            resp = requests.post(
                f"{base}/customers/{cid}/adGroupCriteria:mutate",
                headers=headers,
                json=body,
                timeout=20,
            )
            # This may fail if no ad group context — log and report
            if not resp.ok:
                return jsonify({
                    "ok": False,
                    "error": f"Could not add negative keyword (no campaign specified): {resp.text[:200]}",
                }), 400

        # Mark the search term as added-as-negative in local DB
        try:
            db.session.execute(text("""
                UPDATE search_terms st
                JOIN ads_campaigns c ON c.id = st.campaign_id
                SET st.added_as_negative = 1
                WHERE c.account_id = :aid AND LOWER(st.query) = LOWER(:term)
            """), {"aid": aid, "term": term})
            db.session.commit()
        except Exception:
            db.session.rollback()

        _resolve_issue(aid, "ngrams", "wasted_search_terms")
        return jsonify({"ok": True, "message": f"'{term}' added as negative keyword."})

    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400
    except requests.HTTPError as exc:
        msg = exc.response.text[:300] if exc.response is not None else str(exc)
        current_app.logger.warning("block_search_term API error: %s", msg)
        return jsonify({"ok": False, "error": f"Google Ads API error: {msg}"}), 400
    except Exception as exc:
        current_app.logger.warning("block_search_term error: %s", exc)
        return jsonify({"ok": False, "error": "Unexpected error. Try again or block it manually."}), 500


@cc_actions_bp.route("/pause-campaign", methods=["POST"], endpoint="pause_campaign")
@login_required
def pause_campaign():
    """Pause a campaign via the Google Ads API."""
    aid = current_account_id()
    try:
        data = request.get_json(silent=True) or {}
        campaign_ext_id = str(data.get("campaign_ext_id") or "").strip()
        campaign_name = (data.get("campaign_name") or "this campaign").strip()
        if not campaign_ext_id:
            return jsonify({"ok": False, "error": "No campaign ID provided."}), 400

        cid, _, headers, base = _resolve_gads(aid)

        body = {"operations": [{"updateMask": "status", "update": {
            "resourceName": f"customers/{cid}/campaigns/{campaign_ext_id}",
            "status": "PAUSED",
        }}]}
        resp = requests.post(
            f"{base}/customers/{cid}/campaigns:mutate",
            headers=headers,
            json=body,
            timeout=20,
        )
        resp.raise_for_status()

        # Update local DB status
        try:
            db.session.execute(text("""
                UPDATE ads_campaigns SET status = 'PAUSED'
                WHERE external_id = :ext_id AND account_id = :aid
            """), {"ext_id": campaign_ext_id, "aid": aid})
            db.session.commit()
        except Exception:
            db.session.rollback()

        _resolve_issue(aid, "budget", "zombie_campaigns")

        # Log action to ai_actions if available
        try:
            db.session.execute(text("""
                INSERT INTO ai_actions (account_id, action_type, action_data, status, created_at)
                VALUES (:aid, 'pause_campaign', :data, 'applied', NOW())
            """), {"aid": aid, "data": json.dumps({"campaign_ext_id": campaign_ext_id, "name": campaign_name})})
            db.session.commit()
        except Exception:
            db.session.rollback()

        return jsonify({"ok": True, "message": f"'{campaign_name}' paused. No new spend until you re-enable it."})

    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400
    except requests.HTTPError as exc:
        msg = exc.response.text[:300] if exc.response is not None else str(exc)
        current_app.logger.warning("pause_campaign API error: %s", msg)
        return jsonify({"ok": False, "error": f"Google Ads API error: {msg}"}), 400
    except Exception as exc:
        current_app.logger.warning("pause_campaign error: %s", exc)
        return jsonify({"ok": False, "error": "Unexpected error. Try again or pause it manually."}), 500


@cc_actions_bp.route("/draft-gmb-post", methods=["POST"], endpoint="draft_gmb_post")
@login_required
def draft_gmb_post():
    """Create a GMB draft post via the Business Profile API."""
    aid = current_account_id()
    try:
        data = request.get_json(silent=True) or {}
        post_text = (data.get("post_text") or "").strip()
        if not post_text:
            return jsonify({"ok": False, "error": "Post text is required."}), 400
        if len(post_text) > 1500:
            return jsonify({"ok": False, "error": "Post text too long (max 1500 characters)."}), 400

        at = _gmb_access_token(aid)
        account_id_str, location_id_str = _gmb_first_location(at)

        post_body = {
            "languageCode": "en-US",
            "summary": post_text,
            "topicType": "STANDARD",
        }
        resp = requests.post(
            f"https://mybusiness.googleapis.com/v4/accounts/{account_id_str}/locations/{location_id_str}/localPosts",
            headers={"Authorization": f"Bearer {at}", "Content-Type": "application/json"},
            json=post_body,
            timeout=20,
        )
        resp.raise_for_status()

        _resolve_issue(aid, "gmb", "stale_post")
        return jsonify({
            "ok": True,
            "message": "Post created in Google Business Profile. It may take a few minutes to appear.",
        })

    except ValueError as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400
    except requests.HTTPError as exc:
        msg = exc.response.text[:300] if exc.response is not None else str(exc)
        current_app.logger.warning("draft_gmb_post API error: %s", msg)
        return jsonify({"ok": False, "error": f"GMB API error: {msg}"}), 400
    except Exception as exc:
        current_app.logger.warning("draft_gmb_post error: %s", exc)
        return jsonify({"ok": False, "error": "Unexpected error. Try posting from Google Business Profile directly."}), 500
