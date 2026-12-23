# app/google/utils_ads.py
from __future__ import annotations

import os
import time
from typing import Optional, Sequence, List

import requests
from requests.exceptions import RequestException, Timeout, ConnectionError as RequestsConnectionError, HTTPError
from flask import current_app
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app import db


# Retry configuration for API calls
MAX_RETRIES = 3
RETRY_BACKOFF_BASE = 2  # seconds
RETRY_BACKOFF_MAX = 16  # max backoff seconds


def _retry_with_backoff(func, max_retries: int = MAX_RETRIES, *args, **kwargs):
    """
    Execute a function with exponential backoff retry logic.

    Args:
        func: The function to execute
        max_retries: Maximum number of retry attempts
        *args, **kwargs: Arguments to pass to the function

    Returns:
        The result of the function

    Raises:
        The last exception if all retries fail
    """
    last_exception = None

    for attempt in range(max_retries + 1):
        try:
            return func(*args, **kwargs)
        except (Timeout, RequestsConnectionError, RequestException) as e:
            last_exception = e
            if attempt < max_retries:
                backoff = min(RETRY_BACKOFF_BASE ** attempt, RETRY_BACKOFF_MAX)
                current_app.logger.warning(
                    f"API call failed (attempt {attempt + 1}/{max_retries + 1}), "
                    f"retrying in {backoff}s: {type(e).__name__}: {e}"
                )
                time.sleep(backoff)
            else:
                current_app.logger.error(
                    f"API call failed after {max_retries + 1} attempts: {type(e).__name__}: {e}"
                )
        except Exception as e:
            # Non-retryable errors (auth errors, bad requests, etc.)
            raise

    raise last_exception

# Google Ads API version management
# Supported versions in order of preference (newest first)
# Google typically supports ~3 versions at a time, deprecating oldest every ~12 months
SUPPORTED_ADS_VERSIONS = ["v29", "v28", "v27"]

# Version can be overridden via env; if "auto", will try versions until one works
_ENV_VERSION = os.getenv("GOOGLE_ADS_API_VERSION", "auto").strip() or "auto"

# Cache for the detected working version
_working_version: Optional[str] = None


def _get_ads_api_version() -> str:
    """
    Get the Google Ads API version to use.
    If env is set to a specific version (e.g., "v21"), use that.
    If env is "auto" or not set, use the cached working version or default to newest.
    """
    global _working_version

    # If explicitly set to a specific version, use it
    if _ENV_VERSION != "auto" and _ENV_VERSION.startswith("v"):
        return _ENV_VERSION

    # Return cached working version if available
    if _working_version:
        return _working_version

    # Default to newest supported version
    return SUPPORTED_ADS_VERSIONS[0]


def _set_working_version(version: str) -> None:
    """Cache a version that's confirmed to work."""
    global _working_version
    _working_version = version


def _get_ads_api_base() -> str:
    """Get the base URL for Google Ads API."""
    return f"https://googleads.googleapis.com/{_get_ads_api_version()}"


# For backward compatibility
GOOGLE_ADS_VERSION = _get_ads_api_version()
ADS_API_BASE = _get_ads_api_base()


# ────────────────────────────────────────────────────────────────────────────
# Core helpers
# ────────────────────────────────────────────────────────────────────────────

def _dev_token() -> str:
    """
    Resolve Google Ads developer token from config/env.
    Raises if missing — you must set this.
    """
    tok = (current_app.config.get("GOOGLE_ADS_DEVELOPER_TOKEN")
           or os.getenv("GOOGLE_ADS_DEVELOPER_TOKEN")
           or "").strip()
    if not tok:
        raise RuntimeError("Missing GOOGLE_ADS_DEVELOPER_TOKEN in config/env.")
    return tok


def _digits_only(s: str | int) -> str:
    return "".join(ch for ch in str(s) if ch.isdigit())


def _default_manager_env() -> Optional[str]:
    """
    Optional global fallback MCC / login-customer-id when per-account
    manager id is empty. Useful if you operate an MCC.
    """
    val = current_app.config.get("GOOGLE_LSA_MANAGER_ID") or os.getenv("GOOGLE_LSA_MANAGER_ID")
    return _digits_only(val) if val else None


# ────────────────────────────────────────────────────────────────────────────
# Schema safety: ensure ACCOUNTS has the columns we need
# ────────────────────────────────────────────────────────────────────────────

def _accounts_has_columns(cols: Sequence[str]) -> bool:
    try:
        with db.engine.connect() as conn:
            rows = conn.execute(
                text("""
                    SELECT COLUMN_NAME
                      FROM information_schema.COLUMNS
                     WHERE TABLE_SCHEMA = DATABASE()
                       AND TABLE_NAME   = 'accounts'
                """)
            ).mappings().all()
            have = {r["COLUMN_NAME"] for r in rows}
            return set(cols).issubset(have)
    except Exception as e:
        current_app.logger.warning("Column check failed for accounts: %s", e)
        return False


def ensure_account_ads_columns() -> None:
    needed = ["google_ads_customer_id", "google_ads_manager_id"]
    if _accounts_has_columns(needed):
        return

    try:
        with db.engine.connect() as conn:
            rows = conn.execute(
                text("""
                    SELECT COLUMN_NAME
                      FROM information_schema.COLUMNS
                     WHERE TABLE_SCHEMA = DATABASE()
                       AND TABLE_NAME='accounts'
                """)
            ).mappings().all()
            existing = {r["COLUMN_NAME"] for r in rows}
    except Exception as e:
        current_app.logger.warning("Could not enumerate columns for accounts: %s", e)
        return

    to_add = [c for c in needed if c not in existing]
    if not to_add:
        return

    alter_clauses = []
    if "google_ads_customer_id" in to_add:
        alter_clauses.append("ADD COLUMN google_ads_customer_id VARCHAR(20) NULL")
    if "google_ads_manager_id" in to_add:
        alter_clauses.append("ADD COLUMN google_ads_manager_id VARCHAR(20) NULL")

    ddl = "ALTER TABLE accounts " + ", ".join(alter_clauses)
    try:
        with db.engine.begin() as conn:
            conn.execute(text(ddl))
        current_app.logger.info("Added missing columns on accounts: %s", ", ".join(to_add))
    except Exception as e:
        current_app.logger.warning("ALTER TABLE accounts failed: %s", e)


# ────────────────────────────────────────────────────────────────────────────
# Persisted context (customer / manager IDs) on ACCOUNTS table
# ────────────────────────────────────────────────────────────────────────────

def resolve_ads_context(aid: int) -> dict:
    ensure_account_ads_columns()
    cust = None
    mgr = None

    # Try to get from database first
    try:
        with db.engine.connect() as conn:
            row = (
                conn.execute(
                    text("""
                        SELECT
                          google_ads_customer_id,
                          google_ads_manager_id
                        FROM accounts
                        WHERE id=:aid
                        LIMIT 1
                    """),
                    {"aid": aid},
                ).mappings().first()
            )
            if row:
                cust = row.get("google_ads_customer_id")
                mgr = row.get("google_ads_manager_id")
    except SQLAlchemyError as e:
        current_app.logger.warning("resolve_ads_context: DB error: %s", e)

    # If not found in database, try session state
    if not cust:
        try:
            from flask import session
            ads_state_key = f"ads_state_{aid}"
            if ads_state_key in session and session[ads_state_key]:
                ads_data = session[ads_state_key]
                # customer_id is stored as 'account_name' in the session data
                account_name = ads_data.get("account_name") or ads_data.get("customer_id")
                if account_name:
                    # Make sure it's just digits (customer ID format)
                    cleaned = str(account_name).replace("-", "")
                    if cleaned.isdigit():
                        cust = cleaned
                        current_app.logger.info(f"Got customer_id from session state: {cust}")
        except Exception as e:
            current_app.logger.warning(f"resolve_ads_context: session check failed: {e}")

    # If we found a customer_id in session but not in DB, save it
    if cust and not mgr:
        mgr = _default_manager_env()

    return {"customer_id": cust, "login_customer_id": mgr or _default_manager_env()}


def save_customer_id(aid: int, customer_id: str | int) -> None:
    ensure_account_ads_columns()
    cid = _digits_only(customer_id)
    if not cid:
        raise ValueError("customer_id must contain digits.")
    with db.engine.begin() as conn:
        conn.execute(
            text("""
                UPDATE accounts
                   SET google_ads_customer_id=:cid, updated_at=NOW()
                 WHERE id=:aid
                 LIMIT 1
            """),
            {"aid": aid, "cid": cid},
        )


def save_manager_id(aid: int, manager_id: str | int) -> None:
    ensure_account_ads_columns()
    mid = _digits_only(manager_id)
    if not mid:
        raise ValueError("manager_id must contain digits.")
    with db.engine.begin() as conn:
        conn.execute(
            text("""
                UPDATE accounts
                   SET google_ads_manager_id=:mid, updated_at=NOW()
                 WHERE id=:aid
                 LIMIT 1
            """),
            {"aid": aid, "mid": mid},
        )


# ────────────────────────────────────────────────────────────────────────────
# OAuth tokens (read from your existing google_oauth_tokens table)
# ────────────────────────────────────────────────────────────────────────────

def get_stored_access_token(aid: int, products: Sequence[str] = ("ads", "lsa")) -> Optional[str]:
    with db.engine.connect() as conn:
        for prod in products:
            row = (
                conn.execute(
                    text("""
                        SELECT access_token
                          FROM google_oauth_tokens
                         WHERE account_id=:aid AND product=:prod
                         ORDER BY updated_at DESC
                         LIMIT 1
                    """),
                    {"aid": aid, "prod": prod},
                ).mappings().first()
            )
            if row and row["access_token"]:
                return row["access_token"]
    return None


# ────────────────────────────────────────────────────────────────────────────
# Google Ads “who can I access?” discovery
# ────────────────────────────────────────────────────────────────────────────

def list_accessible_customers(access_token: str, login_customer_id: str | None = None) -> List[str]:
    """
    List accessible Google Ads customers using the official Google Ads library.

    Note: Despite the parameter name, this function works best with a refresh_token
    since the official library handles access token refresh internally.
    For backward compatibility, if an access_token is passed, we attempt to use it,
    but the recommended approach is to pass a refresh_token.
    """
    from google.ads.googleads.client import GoogleAdsClient

    dev_token = _dev_token()
    client_id = current_app.config.get("GOOGLE_ADS_CLIENT_ID") or os.getenv("GOOGLE_ADS_CLIENT_ID")
    client_secret = current_app.config.get("GOOGLE_ADS_CLIENT_SECRET") or os.getenv("GOOGLE_ADS_CLIENT_SECRET")

    # Debug logging (safe - only shows token lengths and partial values)
    current_app.logger.info(
        "list_accessible_customers: token_len=%d, dev_token_len=%d, dev_token_prefix=%s, login_cid=%s",
        len(access_token) if access_token else 0,
        len(dev_token) if dev_token else 0,
        dev_token[:6] + "..." if dev_token and len(dev_token) > 6 else "MISSING",
        login_customer_id or "None"
    )

    # Build config for the official library
    # The token passed could be either access_token or refresh_token
    # The library expects refresh_token, so we'll try that approach
    config = {
        "developer_token": dev_token,
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": access_token,  # May be refresh or access token
        "use_proto_plus": True,
    }

    if login_customer_id:
        config["login_customer_id"] = _digits_only(login_customer_id)

    try:
        client = GoogleAdsClient.load_from_dict(config)
        customer_service = client.get_service("CustomerService")
        response = customer_service.list_accessible_customers()

        # Extract customer IDs from resource names (format: "customers/1234567890")
        customer_ids = [name.split("/")[-1] for name in response.resource_names]
        current_app.logger.info(f"Google Ads API: found {len(customer_ids)} accessible customers")
        return customer_ids

    except Exception as e:
        # Convert exception to string, handling GoogleAdsException specially
        error_str = str(e)

        # GoogleAdsException has failure property with detailed error info
        if hasattr(e, 'failure') and e.failure:
            try:
                for error in e.failure.errors:
                    error_str += f" {error.error_code} {error.message}"
            except Exception:
                pass

        current_app.logger.error(f"list_accessible_customers failed: {type(e).__name__}: {error_str}")

        # Check for NOT_ADS_USER error - Google account isn't linked to any Ads accounts
        if "NOT_ADS_USER" in error_str or "not associated with any Ads accounts" in error_str or "authentication_error" in error_str.lower():
            raise ValueError(
                "This Google account is not associated with any Google Ads accounts. "
                "Please either:\n"
                "1. Sign in with a different Google account that has access to Google Ads, or\n"
                "2. Add this Google account as a user to an existing Google Ads account, or\n"
                "3. Create a new Google Ads account at ads.google.com"
            ) from e

        # Check for UNAUTHENTICATED error - token issues
        if "UNAUTHENTICATED" in error_str:
            raise ValueError(
                "Authentication failed. Please try disconnecting and reconnecting your Google Ads account."
            ) from e

        raise


def pick_and_save_customer_id_after_oauth(aid: int, access_token: str) -> List[str]:
    """
    Convenience:
      - Fetches accessible customer IDs after OAuth.
      - If one ID, saves it immediately for the account.
      - If none or multiple, returns the list so the caller can show a picker.
    Returns the list of IDs (digits-only). The caller decides UI flow for 0 or >1 results.
    """
    ids = list_accessible_customers(access_token)
    if len(ids) == 1:
        save_customer_id(aid, ids[0])
    return ids


# ────────────────────────────────────────────────────────────────────────────
# Request headers + GAQL search (REST)
# ────────────────────────────────────────────────────────────────────────────

def ads_headers(access_token: str, login_customer_id: Optional[str] = None) -> dict:
    """
    Build the Ads API headers.
    - Always include developer token + bearer.
    - Include login-customer-id ONLY when provided (MCC mode).
      Omit for direct mode (no MCC required).
    """
    h = {
        "Authorization": f"Bearer {access_token}",
        "developer-token": _dev_token(),
        "Content-Type": "application/json",
    }
    if login_customer_id:
        h["login-customer-id"] = _digits_only(login_customer_id)
    return h


def google_ads_query_grpc(account_id: int, query: str) -> List[dict]:
    """
    Execute a GAQL query via the gRPC client (google-ads Python library).
    More reliable than the REST endpoint which changes with API versions.
    Returns rows as dicts with snake_case keys.
    """
    import json as _json
    from google.ads.googleads.client import GoogleAdsClient
    from google.protobuf import json_format

    ctx = resolve_ads_context(account_id)
    customer_id = ctx.get("customer_id")
    login_cid = ctx.get("login_customer_id", "")
    if not customer_id:
        raise RuntimeError("No Google Ads customer_id configured for account")

    with db.engine.connect() as conn:
        row = conn.execute(
            text("SELECT credentials_json FROM google_oauth_tokens WHERE account_id=:aid AND product='ads' ORDER BY id DESC LIMIT 1"),
            {"aid": account_id},
        ).mappings().first()
    if not row:
        raise RuntimeError("No OAuth token found for Google Ads")

    creds = _json.loads(row["credentials_json"] or "{}")
    if "token" in creds and "access_token" not in creds:
        creds["access_token"] = creds.pop("token")
    refresh_token = creds.get("refresh_token")
    if not refresh_token:
        raise RuntimeError("No refresh_token in Google Ads credentials")

    client_id = current_app.config.get("GOOGLE_CLIENT_ID") or current_app.config.get("GOOGLE_ADS_CLIENT_ID")
    client_secret = current_app.config.get("GOOGLE_CLIENT_SECRET") or current_app.config.get("GOOGLE_ADS_CLIENT_SECRET")
    dev_token = _dev_token()

    cfg: dict = {
        "developer_token": dev_token,
        "use_proto_plus": True,
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": refresh_token,
    }
    login_cid_clean = _digits_only(login_cid or "")
    if login_cid_clean and len(login_cid_clean) == 10:
        cfg["login_customer_id"] = login_cid_clean

    client = GoogleAdsClient.load_from_dict(cfg)
    svc = client.get_service("GoogleAdsService")
    response = svc.search(customer_id=_digits_only(customer_id), query=query)

    results = []
    for r in response:
        results.append(json_format.MessageToDict(r._pb, preserving_proto_field_name=True))
    return results


def google_ads_search(
    access_token: str,
    customer_id: str | int,
    query: str,
    login_customer_id: Optional[str] = None,
    stream: bool = True,
    timeout: int = 120,
    max_retries: int = MAX_RETRIES,
) -> List[dict]:
    """
    Execute a GAQL search (REST) with retry logic.
      - stream=True uses searchStream (recommended for larger result sets).
      - stream=False uses search (paginated).
    Works with or without MCC (login_customer_id).
    Returns a list of results (combined across stream pages if stream=True).

    Args:
        access_token: OAuth access token
        customer_id: Google Ads customer ID
        query: GAQL query string
        login_customer_id: Optional manager/MCC customer ID
        stream: Use streaming API (default True)
        timeout: Request timeout in seconds (default 120)
        max_retries: Maximum retry attempts on transient failures (default 3)

    Returns:
        List of result dictionaries

    Raises:
        ValueError: If customer_id is missing
        requests.HTTPError: On non-retryable HTTP errors
    """
    if not customer_id:
        raise ValueError("customer_id is required for Google Ads API calls")

    if not access_token:
        raise ValueError("access_token is required for Google Ads API calls")

    cid = _digits_only(customer_id)
    if not cid:
        raise ValueError(f"Invalid customer_id: {customer_id}")

    headers = ads_headers(access_token, login_customer_id)

    def _make_stream_request():
        """Use googleAds:search (searchStream was removed in newer API versions)."""
        for version in SUPPORTED_ADS_VERSIONS:
            url = f"https://googleads.googleapis.com/{version}/customers/{cid}/googleAds:search"
            r = requests.post(url, headers=headers, json={"query": query}, timeout=timeout)

            if r.status_code == 401:
                current_app.logger.error("Google Ads API authentication failed (401)")
                r.raise_for_status()

            if r.status_code == 400:
                body_text = r.text[:2000]
                current_app.logger.error(f"Google Ads API 400 Bad Request body: {body_text}")
                raise ValueError(f"Google Ads API 400: {body_text}")

            if r.status_code == 429:
                current_app.logger.warning("Google Ads API rate limited (429)")
                raise RequestException(f"Rate limited: {r.status_code}")

            if r.status_code == 404:
                current_app.logger.warning(f"Google Ads API {version} returned 404, body: {r.text[:500]}")
                continue

            r.raise_for_status()
            _set_working_version(version)
            data = r.json() or {}
            return [{"results": data.get("results", [])}]

        raise RequestException(f"All Google Ads API versions failed: {SUPPORTED_ADS_VERSIONS}")

    def _make_paginated_request(page_token=None):
        """Make a paginated search request, trying fallback versions on 404."""
        for version in SUPPORTED_ADS_VERSIONS:
            url = f"https://googleads.googleapis.com/{version}/customers/{cid}/googleAds:search"
            body = {"query": query}
            if page_token:
                body["pageToken"] = page_token
            r = requests.post(url, headers=headers, json=body, timeout=timeout)

            if r.status_code == 401:
                current_app.logger.error("Google Ads API authentication failed (401)")
                r.raise_for_status()

            if r.status_code == 400:
                body_text = r.text[:2000]
                current_app.logger.error(f"Google Ads API 400 Bad Request body: {body_text}")
                raise ValueError(f"Google Ads API 400: {body_text}")

            if r.status_code == 429:
                current_app.logger.warning("Google Ads API rate limited (429)")
                raise RequestException(f"Rate limited: {r.status_code}")

            if r.status_code == 404:
                current_app.logger.warning(f"Google Ads API {version} returned 404, trying next version")
                continue

            r.raise_for_status()
            _set_working_version(version)
            return r.json() or {}

        raise RequestException(f"All Google Ads API versions failed: {SUPPORTED_ADS_VERSIONS}")

    # Determine which API versions to attempt.
    # In "auto" mode: use cached working version when available, otherwise iterate all supported.
    if _ENV_VERSION != "auto":
        versions_to_try = [_ENV_VERSION]
    elif _working_version:
        versions_to_try = [_working_version]
    else:
        versions_to_try = list(SUPPORTED_ADS_VERSIONS)

    for ver in versions_to_try:
        _set_working_version(ver)
        iter_results: List[dict] = []
        try:
            if stream:
                payload = _retry_with_backoff(_make_stream_request, max_retries)
                for batch in payload:
                    for row in batch.get("results", []):
                        iter_results.append(row)
            else:
                page_token = None
                while True:
                    payload = _retry_with_backoff(
                        lambda pt=page_token: _make_paginated_request(pt),
                        max_retries
                    )
                    iter_results.extend(payload.get("results", []))
                    page_token = payload.get("nextPageToken")
                    if not page_token:
                        break
            return iter_results
        except HTTPError as e:
            if _ENV_VERSION == "auto" and e.response is not None and e.response.status_code == 404:
                current_app.logger.warning(
                    "Google Ads API %s returned 404 (version not found); trying next version", ver
                )
                continue
            raise

    raise RuntimeError(
        "Google Ads API search failed: endpoint not found on any supported version ("
        + ", ".join(versions_to_try) + ")"
    )


# ────────────────────────────────────────────────────────────────────────────
# Example: GLSA-friendly query wrapper
# ────────────────────────────────────────────────────────────────────────────

def fetch_leads_last_30d(
    aid: int,
    access_token: Optional[str] = None,
    query_override: Optional[str] = None,
) -> List[dict]:
    """
    Example wrapper you can call from your GLSA endpoints.
    - Resolves customer_id (required) and optional manager (login) ID.
    - Uses direct mode when no MCC is present (omits login-customer-id).
    - Accepts an explicit access_token or resolves from stored tokens (ads/lsa).
    """
    ctx = resolve_ads_context(aid)
    customer_id = ctx["customer_id"]
    if not customer_id:
        # Let the route decide how to message this to the user
        raise ValueError("missing_customer_id")

    login_customer_id = ctx["login_customer_id"]  # may be None (direct mode)

    if not access_token:
        from app.google.token_utils import ensure_access_token as _eat
        try:
            access_token, _ = _eat(aid, ("ads", "lsa"))
        except RuntimeError:
            pass
    tok = access_token
    if not tok:
        raise RuntimeError("missing_access_token")

    query = (query_override or """
      SELECT
        customer.id,
        metrics.impressions,
        metrics.clicks,
        campaign.id
      FROM campaign
      WHERE segments.date DURING LAST_30_DAYS
      LIMIT 1000
    """).strip()

    return google_ads_search(
        access_token=tok,
        customer_id=customer_id,
        query=query,
        login_customer_id=login_customer_id,  # None => direct mode
        stream=True,
    )


# ────────────────────────────────────────────────────────────────────────────
# Google Ads Client builder from refresh token
# ────────────────────────────────────────────────────────────────────────────

def client_from_refresh(refresh_token: str, login_customer_id: Optional[str] = None):
    """
    Create a Google Ads API client from a refresh token.

    Args:
        refresh_token: OAuth2 refresh token
        login_customer_id: Optional manager/MCC customer ID

    Returns:
        GoogleAdsClient instance configured for API calls
    """
    from google.ads.googleads.client import GoogleAdsClient

    dev_token = _dev_token()
    client_id = current_app.config.get("GOOGLE_ADS_CLIENT_ID") or os.getenv("GOOGLE_ADS_CLIENT_ID")
    client_secret = current_app.config.get("GOOGLE_ADS_CLIENT_SECRET") or os.getenv("GOOGLE_ADS_CLIENT_SECRET")

    config = {
        "developer_token": dev_token,
        "client_id": client_id,
        "client_secret": client_secret,
        "refresh_token": refresh_token,
        "use_proto_plus": True,
    }

    if login_customer_id:
        config["login_customer_id"] = _digits_only(login_customer_id)

    return GoogleAdsClient.load_from_dict(config)


# ────────────────────────────────────────────────────────────────────────────
# Account Performance Stats
# ────────────────────────────────────────────────────────────────────────────

def fetch_account_performance_stats(
    aid: int,
    days: int = 30,
    access_token: Optional[str] = None,
) -> dict:
    """
    Fetch account-level performance statistics for the decision screen.

    Returns aggregated metrics including:
    - Impressions
    - Clicks
    - CTR
    - Cost
    - Conversions
    - CPA
    - Conversion Rate

    Args:
        aid: Account ID
        days: Number of days to fetch (default: 30)
        access_token: Optional access token (will resolve if not provided)

    Returns:
        Dictionary with performance metrics. Returns empty data structure on error.
    """
    # Default empty result structure
    empty_result = {
        "impressions": 0,
        "clicks": 0,
        "ctr": 0,
        "cost": 0,
        "conversions": 0,
        "all_conversions": 0,
        "conversions_value": 0,
        "avg_cpc": 0,
        "conversion_rate": 0,
        "cost_per_conversion": 0,
        "roas": 0,
        "days": days,
        "has_data": False
    }

    try:
        ctx = resolve_ads_context(aid)
        customer_id = ctx["customer_id"]
        if not customer_id:
            current_app.logger.warning(f"No customer_id found for account {aid}")
            return empty_result

        login_customer_id = ctx["login_customer_id"]
        if not access_token:
            from app.google.token_utils import ensure_access_token as _eat
            try:
                access_token, _ = _eat(aid, ("ads", "lsa"))
            except RuntimeError:
                pass
        tok = access_token
        if not tok:
            current_app.logger.warning(f"No access token found for account {aid}")
            return empty_result

        # Build explicit date range (avoids invalid DURING literals like LAST_60_DAYS)
        from datetime import date as _date, timedelta as _td
        _end = _date.today() - _td(days=1)
        _start = _date.today() - _td(days=days)
        _date_range = f"'{_start}' AND '{_end}'"

        # Query for account-level metrics
        query = f"""
            SELECT
                metrics.impressions,
                metrics.clicks,
                metrics.ctr,
                metrics.cost_micros,
                metrics.conversions,
                metrics.conversions_value,
                metrics.average_cpc,
                metrics.all_conversions
            FROM customer
            WHERE segments.date BETWEEN {_date_range}
        """.strip()

        results = google_ads_search(
            access_token=tok,
            customer_id=customer_id,
            query=query,
            login_customer_id=login_customer_id,
            stream=True,
        )

        # Aggregate metrics
        total_impressions = 0
        total_clicks = 0
        total_cost_micros = 0
        total_conversions = 0
        total_conversions_value = 0
        total_all_conversions = 0

        for row in results:
            metrics = row.get("metrics", {})
            total_impressions += int(metrics.get("impressions", 0))
            total_clicks += int(metrics.get("clicks", 0))
            total_cost_micros += int(metrics.get("costMicros", 0))
            total_conversions += float(metrics.get("conversions", 0))
            total_conversions_value += float(metrics.get("conversionsValue", 0))
            total_all_conversions += float(metrics.get("allConversions", 0))

        # Calculate derived metrics
        total_cost = total_cost_micros / 1_000_000  # Convert micros to dollars
        ctr = (total_clicks / total_impressions * 100) if total_impressions > 0 else 0
        avg_cpc = (total_cost / total_clicks) if total_clicks > 0 else 0
        conversion_rate = (total_conversions / total_clicks * 100) if total_clicks > 0 else 0
        cost_per_conversion = (total_cost / total_conversions) if total_conversions > 0 else 0
        roas = (total_conversions_value / total_cost) if total_cost > 0 else 0

        return {
            "impressions": total_impressions,
            "clicks": total_clicks,
            "ctr": round(ctr, 2),
            "cost": round(total_cost, 2),
            "conversions": round(total_conversions, 1),
            "all_conversions": round(total_all_conversions, 1),
            "conversions_value": round(total_conversions_value, 2),
            "avg_cpc": round(avg_cpc, 2),
            "conversion_rate": round(conversion_rate, 2),
            "cost_per_conversion": round(cost_per_conversion, 2),
            "roas": round(roas, 2),
            "days": days,
            "has_data": total_impressions > 0 or total_clicks > 0 or total_cost > 0
        }

    except Exception as e:
        current_app.logger.error(f"Error fetching account performance stats: {e}")
        return empty_result
