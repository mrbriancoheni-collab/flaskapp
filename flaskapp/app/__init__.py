# app/__init__.py
from __future__ import annotations

import io
import logging
import os as _os

from dotenv import load_dotenv
load_dotenv('/home/revforge/.env', override=False)

from datetime import datetime, timedelta
from logging.handlers import RotatingFileHandler
from pathlib import Path

from flask import Flask, request, abort, redirect, url_for, flash, g, render_template, render_template_string, jsonify
from markupsafe import escape
from flask_login import LoginManager

# ---- Optional deps (graceful if not installed) ------------------------------
try:
    from flask_wtf.csrf import generate_csrf as _real_generate_csrf, CSRFError  # type: ignore
    def _generate_csrf() -> str:
        return _real_generate_csrf()
except Exception:  # pragma: no cover
    CSRFError = None
    def _generate_csrf() -> str:
        return ""

try:
    from flask_limiter import Limiter                # pip install flask-limiter
    from flask_limiter.util import get_remote_address
except Exception:  # pragma: no cover
    Limiter = None
    get_remote_address = None

# Shared extensions (singletons) live in app/extensions.py
from app.extensions import db, csrf, migrate


def _mask_uri(uri: str) -> str:
    """Hide password in logs."""
    try:
        if "@" in uri and "://" in uri:
            head, tail = uri.split("://", 1)
            creds, rest = tail.split("@", 1)
            if ":" in creds:
                user, _pwd = creds.split(":", 1)
                return f"{head}://{user}:***@{rest}"
    except Exception:
        pass
    return uri


def create_app():
    app = Flask(
        __name__,
        static_folder="../static",
        template_folder="../templates",
        instance_relative_config=False,
    )

    # ---- Base config --------------------------------------------------------
    app.config.update(
        SECRET_KEY=_os.getenv("SECRET_KEY", "dev-secret-key"),
        APP_NAME=_os.getenv("APP_NAME", "Grittie"),

        # Email / token salt (for email verify & password reset)
        SECURITY_PASSWORD_SALT=_os.getenv("SECURITY_PASSWORD_SALT", "change-me"),

        # Password policy (strong by default)
        PASSWORD_MIN_LENGTH=12,
        PASSWORD_REQUIRE_UPPER=True,
        PASSWORD_REQUIRE_LOWER=True,
        PASSWORD_REQUIRE_DIGIT=True,
        PASSWORD_REQUIRE_SYMBOL=True,

        # Paid-plan rules
        PAID_PLANS=tuple(_os.getenv("PAID_PLANS", "growth,pro,managed,active,trialing,basic,premium").split(",")),
        PAID_STRIPE_STATES=("active", "trialing"),
        ACCOUNT_TABLE_NAME=_os.getenv("ACCOUNT_TABLE_NAME", "accounts"),
        ACCOUNT_PLAN_FIELD=_os.getenv("ACCOUNT_PLAN_FIELD", "plan"),
        ACCOUNT_STRIPE_FIELD=_os.getenv("ACCOUNT_STRIPE_FIELD", "stripe_status"),
        PRICING_ENDPOINT=_os.getenv("PRICING_ENDPOINT", "main_bp.pricing"),

        # AI models + API keys
        OPENAI_MODEL=_os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
        CLAUDE_MODEL=_os.getenv("CLAUDE_MODEL", "claude-3-haiku-20240307"),
        OPENAI_API_KEY=_os.getenv("OPENAI_API_KEY", ""),

        # Database
        SQLALCHEMY_DATABASE_URI=_os.getenv(
            "SQLALCHEMY_DATABASE_URI",
            "mysql+pymysql://username:password@127.0.0.1:3306/fieldspark?charset=utf8mb4",
        ),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,

        # Auth helper (what keys mean "logged in" in session)
        AUTH_SESSION_KEYS=tuple(_os.getenv("AUTH_SESSION_KEYS", "user_id,user,uid,email").split(",")),

        # Cookies & template reload
        SESSION_COOKIE_HTTPONLY=True,
        SESSION_COOKIE_SAMESITE="Lax",
        TEMPLATES_AUTO_RELOAD=True,
        PREFERRED_URL_SCHEME=_os.getenv("PREFERRED_URL_SCHEME", "https"),

        # Session hardening
        SESSION_REFRESH_EACH_REQUEST=True,
        PERMANENT_SESSION_LIFETIME=timedelta(hours=8),

        # Optional request size cap (e.g., 16 MB)
        MAX_CONTENT_LENGTH=int(_os.getenv("MAX_CONTENT_LENGTH", str(16 * 1024 * 1024))),

        # WordPress automation / Cron
        CRON_SECRET=_os.getenv("CRON_SECRET", ""),
        WP_BASE=_os.getenv("WP_BASE", ""),
        WP_USER=_os.getenv("WP_USER", ""),
        WP_APP_PW=_os.getenv("WP_APP_PW", ""),
    )

    # Enable secure cookies for HTTPS (default on for production)
    if _os.getenv("HTTPS", "on").lower() in ("on", "1", "true", "yes"):
        app.config["SESSION_COOKIE_SECURE"] = True

    # (Optional) .env - load from explicit path for Passenger/production compatibility
    try:
        from dotenv import load_dotenv
        # Search: home dir → project root → app dir
        env_path = Path(__file__).resolve().parent.parent.parent.parent / '.env'
        if not env_path.exists():
            env_path = Path(__file__).resolve().parent.parent.parent / '.env'
        if not env_path.exists():
            env_path = Path(__file__).resolve().parent.parent / '.env'
        if env_path.exists():
            load_dotenv(env_path)
            app.logger.debug(f"Loaded .env from {env_path}")
        else:
            # Fallback to current directory
            load_dotenv()
    except Exception as e:
        # Don't fail if dotenv isn't installed
        pass

    # ---- Load config.py if present -----------------------------------------
    def _load_config_file():
        cfg_env = _os.getenv("APP_CONFIG_FILE")
        if cfg_env and Path(cfg_env).exists():
            app.config.from_pyfile(cfg_env)
            app.logger.info(f"Loaded config from APP_CONFIG_FILE={cfg_env}")
            return True

        # Try to load from Config class in app/config.py
        try:
            from app.config import Config
            app.config.from_object(Config)
            app.logger.info("Loaded config from app.config.Config")
            return True
        except ImportError:
            pass

        # Fallback to file-based config
        candidates = [
            Path(__file__).resolve().parent.parent / "config.py",
            Path(__file__).resolve().parent / "config.py",
        ]
        for p in candidates:
            if p.exists():
                app.config.from_pyfile(str(p))
                app.logger.info(f"Loaded config from {p}")
                return True

        app.logger.warning("No config.py found; continuing with env-only configuration")
        return False

    _load_config_file()

    # ---- Bridge GSC env vars into Google OAuth client config ---------------
    from urllib.parse import urlparse
    cid   = _os.getenv("GOOGLE_SEARCH_CONSOLE_CLIENT_ID", "").strip()
    csec  = _os.getenv("GOOGLE_SEARCH_CONSOLE_SECRET", "").strip()
    redir = _os.getenv("GOOGLE_SEARCH_CONSOLE_REDIRECT_URI", "").strip()
    if cid and csec and redir and not app.config.get("GOOGLE_OAUTH_CLIENT_CONFIG"):
        u = urlparse(redir)
        origin = f"{u.scheme}://{u.netloc}" if u.scheme and u.netloc else None
        app.config["GOOGLE_OAUTH_CLIENT_CONFIG"] = {
            "web": {
                "client_id": cid,
                "client_secret": csec,
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
                "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                "redirect_uris": [redir],
                "javascript_origins": [origin] if origin else [],
            }
        }

    # ---- Ads config passthrough --------------------------------------------
    dev = _os.environ.get("GOOGLE_ADS_DEVELOPER_TOKEN")
    if dev:
        app.config["GOOGLE_ADS_DEVELOPER_TOKEN"] = dev.strip()
    login = _os.environ.get("GOOGLE_ADS_LOGIN_CUSTOMER_ID")
    if login:
        app.config["GOOGLE_ADS_LOGIN_CUSTOMER_ID"] = login.replace("-", "").strip()

    # OAuth credentials for ads-grader
    client_id = _os.environ.get("GOOGLE_ADS_CLIENT_ID")
    if client_id:
        app.config["GOOGLE_ADS_CLIENT_ID"] = client_id.strip()
    client_secret = _os.environ.get("GOOGLE_ADS_CLIENT_SECRET")
    if client_secret:
        app.config["GOOGLE_ADS_CLIENT_SECRET"] = client_secret.strip()
    # Ads-grader uses its own redirect URI (separate from main Google OAuth)
    redirect_uri = _os.environ.get("GOOGLE_ADS_REDIRECT_URI")
    if redirect_uri:
        app.config["GOOGLE_ADS_REDIRECT_URI"] = redirect_uri.strip()
    else:
        # Default redirect URI for ads-grader
        app.config["GOOGLE_ADS_REDIRECT_URI"] = "https://grittie.io/ads-grader/connect/callback"

    def _protect(key):
        if not app.config.get(key):
            val = _os.environ.get(key)
            if val:
                app.config[key] = val.strip() if key.endswith("_TOKEN") else val.replace("-", "").strip()
    app.config["__protect_ads_config__"] = _protect

    app.logger.info(
        "Ads config: dev_token_len=%s, login_cid=%s, client_id=%s, redirect_uri=%s",
        len(app.config.get("GOOGLE_ADS_DEVELOPER_TOKEN") or ""),
        app.config.get("GOOGLE_ADS_LOGIN_CUSTOMER_ID") or "None",
        "SET" if app.config.get("GOOGLE_ADS_CLIENT_ID") else "NOT SET",
        app.config.get("GOOGLE_ADS_REDIRECT_URI") or "default",
    )

    # ---- Logging (file handler + optional stderr) --------------------------
    _app_dir = Path(__file__).resolve().parent.parent  # flaskapp/
    log_path = _os.getenv("APP_ERROR_LOG", str(_app_dir / "stderr.log"))
    try:
        _os.makedirs(_os.path.dirname(log_path), exist_ok=True)
        file_handler = RotatingFileHandler(log_path, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))

        app.logger.handlers.clear()
        app.logger.addHandler(file_handler)

        # Only add stderr handler if stderr is writable (Passenger/LiteSpeed
        # may close it, which would crash StreamHandler on first write).
        try:
            import sys as _sys
            if _sys.stderr and not _sys.stderr.closed:
                stderr_handler = logging.StreamHandler()
                stderr_handler.setLevel(logging.INFO)
                stderr_handler.setFormatter(logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s"))
                app.logger.addHandler(stderr_handler)
        except Exception:
            pass  # no stderr — file handler is enough

        app.logger.setLevel(logging.INFO)
        app.logger.propagate = False
        app.logger.info(f"=== APP STARTED === Logging to: {log_path}")
    except Exception as log_err:
        # Last resort: at least keep a file handler so the app can start
        try:
            app.logger.handlers.clear()
            fallback = RotatingFileHandler(log_path, maxBytes=1_000_000, backupCount=3)
            app.logger.addHandler(fallback)
            app.logger.setLevel(logging.INFO)
            app.logger.error(f"Failed to setup file logging: {log_err}")
        except Exception:
            pass  # cannot log at all — but do NOT crash the app

    # ---- DB / Extensions init ----------------------------------------------
    db.init_app(app)
    migrate.init_app(app, db)
    try:
        csrf.init_app(app)  # is a no-op shim if flask-wtf not installed
    except Exception as e:
        app.logger.warning(f"CSRF init failed: {e}")

    # ---- ProxyFix middleware for reverse proxy HTTPS detection -------------
    # This ensures Flask correctly detects HTTPS when behind Nginx/Apache
    from werkzeug.middleware.proxy_fix import ProxyFix
    app.wsgi_app = ProxyFix(
        app.wsgi_app,
        x_for=1,      # Trust X-Forwarded-For
        x_proto=1,    # Trust X-Forwarded-Proto (critical for HTTPS detection)
        x_host=1,     # Trust X-Forwarded-Host
        x_prefix=0,   # Do NOT trust X-Forwarded-Prefix: if LiteSpeed/Passenger
                      # sends X-Forwarded-Prefix=/ it strips the leading slash
                      # from PATH_INFO, leaving "" which matches no Flask route.
    )

    # ---- Belt-and-suspenders: normalize PATH_INFO/SCRIPT_NAME after ProxyFix
    # passenger_wsgi.py also does this before calling Flask, but ProxyFix runs
    # inside Flask.__call__, so we add a second guard here to handle any edge
    # case where SCRIPT_NAME='/' or PATH_INFO='' slips through after ProxyFix.
    _post_proxy_wsgi = app.wsgi_app
    def _inner_fix_path(environ, start_response):
        if environ.get("SCRIPT_NAME") == "/":
            environ["SCRIPT_NAME"] = ""
        if not environ.get("PATH_INFO"):
            environ["PATH_INFO"] = "/"
        return _post_proxy_wsgi(environ, start_response)
    app.wsgi_app = _inner_fix_path

    # ---- Flask-Login init ---------------------------------------------------
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "auth_bp.login"
    login_manager.session_protection = "strong"

    @login_manager.user_loader
    def load_user(user_id: str):
        try:
            from app.models import User
            return User.query.get(int(user_id))
        except Exception:
            return None

    # ---- Load models early (optional) --------------------------------------
    try:
        from app import models  # noqa: F401
        try:
            from app import models_fbads  # noqa: F401
        except Exception:
            app.logger.debug("models_fbads not loaded (optional)")
        try:
            from app import models_alerts  # noqa: F401
        except Exception:
            app.logger.debug("models_alerts not loaded (optional)")
        try:
            from app import models_ai_actions  # noqa: F401
        except Exception:
            app.logger.debug("models_ai_actions not loaded (optional)")
    except Exception:
        app.logger.exception("Failed to import app.models early")

    # ---- Redis + Limiter (resilient) ---------------------------------------
    try:
        import redis  # pip install redis

        def _probe_redis(url: str, log_error: bool = True) -> bool:
            """Probe Redis connectivity. Returns True if connection succeeds."""
            if not url:
                return False
            try:
                client = redis.from_url(url, decode_responses=True, socket_timeout=2)
                client.ping()
                return True
            except Exception as e:
                if log_error:
                    app.logger.warning(f"Redis probe failed: {e}")
                return False

        REDIS_URL = _os.getenv("REDIS_URL", "")
        # Probe Redis once and cache the result to avoid duplicate warnings
        redis_available = _probe_redis(REDIS_URL, log_error=True)

        app.redis = None
        if redis_available:
            app.redis = redis.from_url(REDIS_URL, decode_responses=True, socket_timeout=3)
            app.logger.info("Connected to Redis")
        else:
            app.logger.warning("Redis not available; continuing without app Redis client")

        if Limiter and get_remote_address:
            preferred = _os.getenv("RATELIMIT_STORAGE_URI") or REDIS_URL
            storage_uri = "memory://"

            # Reuse cached result if preferred URL is same as REDIS_URL
            if preferred != "memory://":
                if preferred == REDIS_URL:
                    if redis_available:
                        storage_uri = preferred
                else:
                    # Different URL - probe without logging to avoid duplicate warnings
                    if _probe_redis(preferred, log_error=False):
                        storage_uri = preferred

            limiter = Limiter(
                key_func=get_remote_address,
                storage_uri=storage_uri,
                default_limits=["200 per day", "50 per hour"],
                in_memory_fallback_enabled=True,
            )
            limiter.init_app(app)
            app.logger.info(f"Rate limit storage: {storage_uri}")
        else:
            limiter = None
    except Exception as e:
        app.logger.warning(f"Limiter/Redis disabled: {e}")
        limiter = None

    app.logger.info(f"Logger initialized. DB: {_mask_uri(app.config['SQLALCHEMY_DATABASE_URI'])}")

    # ---- Jinja globals / helpers -------------------------------------------
    @app.context_processor
    def inject_globals_and_helpers():
        def is_logged_in():
            from flask import session as _s
            keys = app.config.get("AUTH_SESSION_KEYS", ("user_id", "user", "uid", "email"))
            return any(_s.get(k) for k in keys)

        def current_user_id():
            from flask import session as _s
            keys = app.config.get("AUTH_SESSION_KEYS", ("user_id", "user", "uid", "email"))
            for k in keys:
                val = _s.get(k)
                if val:
                    return val
            return None

        def get_current_account():
            """Get the current account object for the logged-in user."""
            try:
                from flask_login import current_user
                if current_user and current_user.is_authenticated:
                    return current_user.account
            except Exception:
                pass
            return None

        def _variants(name: str):
            return (
                name,
                f"main_bp.{name}",
                f"auth_bp.{name}",
                f"account_bp.{name}",
                f"wp_bp.{name}",
                f"google_bp.{name}",
                f"gmb_bp.{name}",
                f"ads_grader_bp.{name}",
                # optional legacy prefixes:
                f"auth.{name}",
                f"account.{name}",
                f"wp.{name}",
                f"google.{name}",
            )

        def has_endpoint(name: str) -> bool:
            return any(v in app.view_functions for v in _variants(name))

        def ep(name: str) -> str:
            for v in _variants(name):
                if v in app.view_functions:
                    return v
            return name

        def csp_nonce():
            """Return the CSP nonce for inline scripts."""
            return getattr(g, "csp_nonce", "")

        return {
            "app_name": app.config["APP_NAME"],
            "year": datetime.now().year,
            "current_year": datetime.utcnow().year,
            "csrf_token": _generate_csrf,
            "csp_nonce": csp_nonce,
            "is_logged_in": is_logged_in,
            "current_user_id": current_user_id,
            "current_account": get_current_account(),
            "has_endpoint": has_endpoint,
            "ep": ep,
        }

    @app.context_processor
    def ai_flags():
        """
        Provide AI and payment status flags to all templates.
        Returns is_paid as False for non-logged-in users or any errors.
        """
        try:
            from app.auth.utils import is_paid_account as _is_paid, is_logged_in

            # Only check payment status if user is logged in
            if is_logged_in():
                is_paid = bool(_is_paid())
            else:
                is_paid = False

            return {
                "ai_enabled": is_paid,
                "is_paid": is_paid
            }
        except Exception as e:
            # Log the error but don't break the page
            app.logger.warning(f"Error in ai_flags context processor: {e}")
            return {
                "ai_enabled": False,
                "is_paid": False
            }

    # ---- Security headers (nonce + CSP) ------------------------------------
    @app.before_request
    def _set_nonce():
        import secrets
        g.csp_nonce = secrets.token_urlsafe(16)

    @app.after_request
    def _security_headers(resp):
        nonce = getattr(g, "csp_nonce", "")

        # Security headers
        resp.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        if app.config.get("PREFERRED_URL_SCHEME", "https") == "https":
            resp.headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains; preload")
        resp.headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=(), payment=()")

        resp.headers.setdefault(
            "Content-Security-Policy",
            "default-src 'self'; "
            "img-src 'self' data: https:; "
            "media-src 'self'; "
            "style-src 'self' 'unsafe-inline' https://cdnjs.cloudflare.com https://fonts.googleapis.com; "
            "font-src 'self' data: https://fonts.gstatic.com https://cdnjs.cloudflare.com; "
            f"script-src 'self' 'nonce-{nonce}' https://cdn.tailwindcss.com https://cdnjs.cloudflare.com "
            "https://www.googletagmanager.com https://www.google-analytics.com https://js.stripe.com; "
            "connect-src 'self' https://api.stripe.com https://www.google-analytics.com "
            "https://www.googletagmanager.com https://www.google.com https://*.google.com; "
            "frame-src 'self' https://js.stripe.com https://hooks.stripe.com https://www.googletagmanager.com; "
            "frame-ancestors 'self'; base-uri 'self'; "
            "form-action 'self' https://checkout.stripe.com https://*.stripe.com"
        )

        # Performance: Aggressive caching for static files — only on 200 OK.
        # Never cache errors; a cached 404 would permanently break assets.
        if resp.status_code == 200:
            if request.path.startswith('/static/'):
                resp.headers["Cache-Control"] = "public, max-age=31536000, immutable"
                resp.headers["Expires"] = (datetime.utcnow() + timedelta(days=365)).strftime('%a, %d %b %Y %H:%M:%S GMT')
            elif request.path.endswith(('.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.svg', '.woff', '.woff2', '.ttf', '.ico')):
                resp.headers["Cache-Control"] = "public, max-age=604800"
                resp.headers["Expires"] = (datetime.utcnow() + timedelta(days=7)).strftime('%a, %d %b %Y %H:%M:%S GMT')
        elif resp.status_code >= 400 and request.path.startswith('/static/'):
            # Ensure errors on static paths are never cached
            resp.headers["Cache-Control"] = "no-store"

        return resp

    # Enable loop controls in Jinja
    app.jinja_env.add_extension('jinja2.ext.loopcontrols')

    # ---- Register blueprints -----------------------------------------------
    try:
        from app.auth import auth_bp
        app.register_blueprint(auth_bp)
        app.logger.info("auth_bp registered")
    except Exception:
        app.logger.exception("Failed to import auth_bp")

    try:
        from app.views import main_bp
        app.register_blueprint(main_bp)
        app.logger.info("main_bp registered")
    except Exception:
        app.logger.exception("Failed to import main_bp")
        # Fallback: register / directly so the homepage always works
        @app.route("/", endpoint="home")
        def _home_fallback():
            try:
                return render_template("home.html")
            except Exception as _e:
                app.logger.exception("home.html render failed: %s", _e)
                return "Grittie — coming soon", 200

    try:
        from app.account import account_bp, stripe_webhook
        app.register_blueprint(account_bp)
        app.logger.info("account_bp registered")
        try:
            csrf.exempt(stripe_webhook)
        except Exception as e:
            app.logger.warning(f"Could not exempt Stripe webhook from CSRF: {e}")
    except Exception:
        app.logger.exception("Failed to import account_bp")

    # Extra account route modules (attach to account_bp after registration)
    try:
        import app.account.revenue_attribution_routes  # noqa: F401
        import app.account.capacity_bidding_routes     # noqa: F401
        import app.account.phone_verification_routes   # noqa: F401
        import app.account.action_routes               # noqa: F401
        import app.account.autopilot_routes            # noqa: F401
        import app.account.trade_profile_routes        # noqa: F401
        import app.account.performance_timeline_routes # noqa: F401
        import app.account.chat_routes                 # noqa: F401
        import app.account.proactive_card_routes       # noqa: F401
        import app.account.rsa_generator_routes        # noqa: F401
        import app.account.billboard_routes            # noqa: F401
        app.logger.info("Extra account routes registered")
    except Exception:
        app.logger.warning("Failed to import extra account route modules (safe to ignore on reload)")

    # Budget Intelligence Features
    try:
        from app.account.auto_budget_routes import auto_budget_bp
        app.register_blueprint(auto_budget_bp)
        app.logger.info("auto_budget_bp registered at /account/auto-budget")
    except Exception:
        app.logger.exception("Failed to import/register auto_budget_bp")

    try:
        from app.account.competitive_routes import competitive_bp
        app.register_blueprint(competitive_bp)
        app.logger.info("competitive_bp registered at /account/competitive")
    except Exception:
        app.logger.exception("Failed to import/register competitive_bp")

    try:
        from app.account.budget_groups_routes import budget_groups_bp
        app.register_blueprint(budget_groups_bp)
        app.logger.info("budget_groups_bp registered at /account/budget-groups")
    except Exception:
        app.logger.exception("Failed to import/register budget_groups_bp")

    try:
        from app.api import api_bp
        app.register_blueprint(api_bp)
        app.logger.info("api_bp registered")
    except Exception:
        app.logger.exception("Failed to import/register api_bp")

    try:
        from app.onboarding import onboarding_bp
        app.register_blueprint(onboarding_bp)
        app.logger.info("onboarding_bp registered")
    except Exception:
        app.logger.exception("Failed to import/register onboarding_bp")

    try:
        from app.strategy import strategy_bp
        app.register_blueprint(strategy_bp, url_prefix="/account/strategy")
    except Exception:
        app.logger.exception("Failed to register strategy_bp")

    try:
        from app.wp import wp_bp
        app.register_blueprint(wp_bp, url_prefix="/account/wp")
        app.logger.info("wp_bp registered at /account/wp")

        if "wp_bp.edit_lookup" not in app.view_functions:
            def _wp_edit_stub():
                flash("Editing existing pages is coming soon. Redirected to Publisher for now.", "warning")
                return redirect(url_for("wp_bp.publisher"))
            app.add_url_rule(
                "/account/wp/edit",
                endpoint="wp_bp.edit_lookup",
                view_func=_wp_edit_stub,
                methods=["GET"],
            )
            app.logger.info("Stub route registered for wp_bp.edit_lookup -> /account/wp/edit")
    except Exception:
        app.logger.exception("Failed to import wp_bp")

    try:
        from app.wp_legacy_redirect import wp_legacy
        app.register_blueprint(wp_legacy)
        app.logger.info("wp legacy redirects enabled")
    except Exception:
        app.logger.warning("wp legacy redirects not enabled")

    try:
        from app.pov import pov_bp
        app.register_blueprint(pov_bp)
        app.logger.info("pov_bp registered")
    except Exception:
        app.logger.exception("Failed to import/register pov_bp")

    try:
        from app.google import google_bp
        app.register_blueprint(google_bp)
        app.logger.info("google_bp registered at /account/google")
    except Exception:
        app.logger.exception("Failed to import google_bp")

    try:
        from app.google.agents_routes import agents_bp
        app.register_blueprint(agents_bp)
        app.logger.info("agents_bp registered at /account/google/ads/agents")
    except Exception:
        app.logger.exception("Failed to import/register agents_bp")

    try:
        from app.google.autonomous_routes import autonomous_bp
        app.register_blueprint(autonomous_bp)
        app.logger.info("autonomous_bp registered at /account/google/autonomous")
    except Exception:
        app.logger.exception("Failed to import/register autonomous_bp")

    try:
        from app.google.consolidated_routes import consolidated_bp
        app.register_blueprint(consolidated_bp)
        app.logger.info("consolidated_bp registered (ai-control, budget-plan, intelligence)")
    except Exception:
        app.logger.exception("Failed to import/register consolidated_bp")

    try:
        from app.google.account_wizard_routes import account_wizard_bp
        app.register_blueprint(account_wizard_bp)
        app.logger.info("account_wizard_bp registered at /account/google/ads/setup-wizard")
    except Exception:
        app.logger.exception("Failed to import/register account_wizard_bp")

    try:
        from app.google.budget_routes import budget_bp
        app.register_blueprint(budget_bp)
        app.logger.info("budget_bp registered at /account/google/ads/budget")
    except Exception:
        app.logger.exception("Failed to import/register budget_bp")

    try:
        from app.google.alerts_routes import alerts_bp
        app.register_blueprint(alerts_bp)
        app.logger.info("alerts_bp registered at /account/google/ads/alerts")
    except Exception:
        app.logger.exception("Failed to import/register alerts_bp")

    try:
        from app.google.forecasting_routes import forecasting_bp
        app.register_blueprint(forecasting_bp)
        app.logger.info("forecasting_bp registered at /account/google/ads/forecasting")
    except Exception:
        app.logger.exception("Failed to import/register forecasting_bp")

    try:
        from app.google.auto_budget_routes import auto_budget_bp
        app.register_blueprint(auto_budget_bp)
        app.logger.info("auto_budget_bp registered at /account/google/ads/auto-budget")
    except Exception:
        app.logger.exception("Failed to import/register auto_budget_bp")

    try:
        from app.google.competitive_routes import competitive_bp
        app.register_blueprint(competitive_bp)
        app.logger.info("competitive_bp registered at /account/google/ads/competitive")
    except Exception:
        app.logger.exception("Failed to import/register competitive_bp")

    try:
        from app.google.pacing_routes import pacing_bp
        app.register_blueprint(pacing_bp)
        app.logger.info("pacing_bp registered at /account/google/ads/pacing")
    except Exception:
        app.logger.exception("Failed to register pacing_bp")

    try:
        from app.google.ngram_routes import ngram_bp
        app.register_blueprint(ngram_bp)
        app.logger.info("ngram_bp registered at /account/google/ads/ngrams")
    except Exception:
        app.logger.exception("Failed to register ngram_bp")

    try:
        from app.google.keyword_promotion_routes import keyword_promotion_bp
        app.register_blueprint(keyword_promotion_bp)
        app.logger.info("keyword_promotion_bp registered at /account/google/ads/keyword-opportunities")
    except Exception:
        app.logger.exception("Failed to register keyword_promotion_bp")

    try:
        from app.google.quality_score_routes import quality_score_bp
        app.register_blueprint(quality_score_bp)
        app.logger.info("quality_score_bp registered at /account/google/ads/quality-score")
    except Exception:
        app.logger.exception("Failed to register quality_score_bp")

    try:
        from app.google.paid_organic_routes import paid_organic_bp
        app.register_blueprint(paid_organic_bp)
        app.logger.info("paid_organic_bp registered at /account/google/ads/paid-organic")
    except Exception:
        app.logger.exception("Failed to register paid_organic_bp")

    try:
        from app.google.roas_routes import roas_bp
        app.register_blueprint(roas_bp)
        app.logger.info("roas_bp registered at /account/google/ads/roas")
    except Exception:
        app.logger.exception("Failed to register roas_bp")

    try:
        from app.google.audience_routes import audience_bp
        app.register_blueprint(audience_bp)
        app.logger.info("audience_bp registered at /account/google/ads/audiences")
    except Exception:
        app.logger.exception("Failed to register audience_bp")

    try:
        from app.google.google_protection_routes import google_protection_bp
        app.register_blueprint(google_protection_bp)
        app.logger.info("google_protection_bp registered")
    except Exception:
        app.logger.exception("Failed to register google_protection_bp")

    try:
        from app.google.landing_page_routes import landing_page_bp
        app.register_blueprint(landing_page_bp)
        app.logger.info("landing_page_bp registered")
    except Exception:
        app.logger.exception("Failed to register landing_page_bp")

    try:
        from app.google.budget_realloc_routes import budget_realloc_bp
        app.register_blueprint(budget_realloc_bp)
        app.logger.info("budget_realloc_bp registered")
    except Exception:
        app.logger.exception("Failed to register budget_realloc_bp")

    try:
        from app.google.mobile_actions_routes import mobile_actions_bp
        app.register_blueprint(mobile_actions_bp)
        app.logger.info("mobile_actions_bp registered")
    except Exception:
        app.logger.exception("Failed to register mobile_actions_bp")

    try:
        from app.google.negative_audit_routes import negative_audit_bp
        app.register_blueprint(negative_audit_bp)
        app.logger.info("negative_audit_bp registered at /account/google/ads/negative-audit")
    except Exception:
        app.logger.exception("Failed to register negative_audit_bp")

    try:
        from app.google.weekly_briefing_routes import weekly_briefing_bp
        app.register_blueprint(weekly_briefing_bp)
        app.logger.info("weekly_briefing_bp registered")
    except Exception:
        app.logger.exception("Failed to register weekly_briefing_bp")

    try:
        from app.account.command_center_routes import command_center_bp
        app.register_blueprint(command_center_bp)
        app.logger.info("command_center_bp registered at /account/command-center")
    except Exception:
        app.logger.exception("Failed to register command_center_bp")

    try:
        from app.account.cc_actions_routes import cc_actions_bp
        app.register_blueprint(cc_actions_bp)
        app.logger.info("cc_actions_bp registered at /account/command-center/actions")
    except Exception:
        app.logger.exception("Failed to register cc_actions_bp")

    try:
        from app.glsa import glsa_bp
        app.register_blueprint(glsa_bp, url_prefix="/account/glsa")
        app.logger.info("glsa_bp registered at /account/glsa")
    except Exception as e:
        app.logger.exception("Failed to register glsa_bp: %s", e)

    try:
        from app.yelp import yelp_bp
        app.register_blueprint(yelp_bp, url_prefix="/account/yelp")
        app.logger.info("yelp_bp registered at /account/yelp")
    except Exception as e:
        app.logger.exception("Failed to register yelp_bp: %s", e)

    try:
        from app.fbads import fbads_bp
        app.register_blueprint(fbads_bp, url_prefix="/account/fbads")
        app.logger.info("fbads_bp registered at /account/fbads")
    except Exception as e:
        app.logger.warning("fbads_bp not registered: %s", e)

    try:
        from app.legal import legal_bp
        app.register_blueprint(legal_bp)
    except Exception:
        app.logger.exception("Failed to register legal_bp")

    try:
        from app.billing.routes import billing_bp
        app.register_blueprint(billing_bp)
        app.logger.info("billing_bp registered at /billing")
    except Exception:
        app.logger.exception("Failed to register billing_bp")

    try:
        from app.pages import pages_bp
        app.register_blueprint(pages_bp)
        app.logger.info("pages_bp registered (about, contact, security)")
    except Exception:
        app.logger.exception("Failed to register pages_bp")

    try:
        from app.public import public_bp
        app.register_blueprint(public_bp)
        app.logger.info("public_bp registered")
    except Exception:
        app.logger.exception("Failed to register public_bp")

    try:
        from app.social import social_bp
        app.register_blueprint(social_bp)
        app.logger.info("social_bp registered at /social")
    except Exception:
        app.logger.exception("Failed to register social_bp")

    try:
        from app.gmb import gmb_bp
        app.register_blueprint(gmb_bp)  # url_prefix defined in blueprint
        app.logger.info("gmb_bp registered at /account/gmb")
    except Exception:
        app.logger.exception("Failed to register gmb_bp")

    try:
        from app.seo import seo_bp
        app.register_blueprint(seo_bp, url_prefix="/account/seo")
        app.logger.info("seo_bp registered at /account/seo")
    except Exception:
        app.logger.exception("Failed to register seo_bp")

    try:
        from app.reports import reports_bp
        app.register_blueprint(reports_bp, url_prefix="/account/reports")
        app.logger.info("reports_bp registered at /account/reports")
    except Exception:
        app.logger.exception("Failed to register reports_bp")

    try:
        from app.linkedin import linkedin_bp
        app.register_blueprint(linkedin_bp)  # url_prefix defined in blueprint
        app.logger.info("linkedin_bp registered at /account/linkedin")
    except Exception:
        app.logger.exception("Failed to register linkedin_bp")

    try:
        from app.fbads.data_deletion import data_deletion_bp
        app.register_blueprint(data_deletion_bp, url_prefix="/account")
        from app.fbads.data_governance import data_bp
        app.register_blueprint(data_bp, url_prefix="/account")
    except Exception:
        app.logger.exception("Failed to register FB data governance blueprints")

    try:
        from app.maps import maps_bp
        app.register_blueprint(maps_bp, url_prefix="/account/maps")
        app.logger.info("maps_bp registered at /account/maps")
    except Exception:
        app.logger.exception("Failed to register maps_bp")

    try:
        from app.campaigns import campaigns_catalog_bp
        app.register_blueprint(campaigns_catalog_bp)  # url_prefix set in blueprint
        app.logger.info("campaigns_catalog_bp registered at /account/campaigns")
    except Exception:
        app.logger.exception("Failed to register campaigns_bp")

    try:
        from app.google.ads import gads_bp
        app.register_blueprint(gads_bp)  # no extra prefix here
    except Exception:
        app.logger.exception("Failed to register gads_bp")

    try:
        from app.google.dayparting_routes import dayparting_bp
        app.register_blueprint(dayparting_bp)
        app.logger.info("dayparting_bp registered at /account/google/ads/dayparting")
    except Exception:
        app.logger.exception("Failed to register dayparting_bp")

    try:
        from app.google.rsa_routes import rsa_bp
        app.register_blueprint(rsa_bp)
        app.logger.info("rsa_bp registered at /account/google/ads/rsa")
    except Exception:
        app.logger.exception("Failed to register rsa_bp")

    try:
        from app.google.auction_insights_routes import auction_insights_bp
        app.register_blueprint(auction_insights_bp)
        app.logger.info("auction_insights_bp registered at /account/google/ads/competitors")
    except Exception:
        app.logger.exception("Failed to register auction_insights_bp")

    try:
        from app.google.offline_conversions_routes import offline_conv_bp
        app.register_blueprint(offline_conv_bp)
        app.logger.info("offline_conv_bp registered at /account/google/ads/offline-conversions")
    except Exception:
        app.logger.exception("Failed to register offline_conv_bp")

    try:
        from app.integrations import integrations_hub_bp
        app.register_blueprint(integrations_hub_bp)
        app.logger.info("integrations_hub_bp registered at /account/integrations")
    except Exception:
        app.logger.exception("Failed to register integrations_hub_bp")

    try:
        from app.google.skimmer_routes import skimmer_bp
        app.register_blueprint(skimmer_bp)
        app.logger.info("skimmer_bp registered at /account/integrations/skimmer")
    except Exception:
        app.logger.exception("Failed to register skimmer_bp")

    try:
        from app.multiloc import multiloc_bp
        app.register_blueprint(multiloc_bp)
        app.logger.info("multiloc_bp registered")
    except Exception:
        app.logger.exception("Failed to register multiloc_bp")

    try:
        from app.google.gclid_capture_routes import gclid_capture_bp
        app.register_blueprint(gclid_capture_bp)
        app.logger.info("gclid_capture_bp registered at /track")
    except Exception:
        app.logger.exception("Failed to register gclid_capture_bp")

    try:
        from app.google.lead_form_routes import lead_form_bp
        app.register_blueprint(lead_form_bp)
        app.logger.info("lead_form_bp registered at /webhooks/google + /account/integrations/lead-forms")
    except Exception:
        app.logger.exception("Failed to register lead_form_bp")

    try:
        from app.telephony import telephony_bp
        app.register_blueprint(telephony_bp)
        app.logger.info("telephony_bp registered at /telephony")
    except Exception:
        app.logger.exception("Failed to register telephony_bp")

    # Disabled old SMTP-based test email route - now using Mailgun API in admin_bp
    # try:
    #     from app.test_email import test_mail_bp
    #     app.register_blueprint(test_mail_bp)
    # except Exception:
    #     app.logger.exception("Failed to register test_mail_bp")

    # --- Admin (employees only; direct URL; no public link) -----------------
    try:
        from app.admin.routes import admin_bp
        app.register_blueprint(admin_bp)  # url_prefix is set inside the blueprint (/admin)
        app.logger.info("admin_bp registered")
    except Exception:
        app.logger.exception("Failed to register admin_bp")

    try:
        from app.admin.agent_config_routes import agent_config_bp
        app.register_blueprint(agent_config_bp)  # url_prefix=/admin/agents
        app.logger.info("agent_config_bp registered at /admin/agents")
    except Exception:
        app.logger.exception("Failed to register agent_config_bp")

    try:
        from app.admin.knowledge_routes import knowledge_bp
        app.register_blueprint(knowledge_bp)  # url_prefix=/admin/knowledge
        app.logger.info("knowledge_bp registered at /admin/knowledge")
    except Exception:
        app.logger.exception("Failed to register knowledge_bp")

    try:
        from app.admin.email_workflow_routes import email_workflow_bp
        app.register_blueprint(email_workflow_bp)  # url_prefix=/admin/email-workflows
        app.logger.info("email_workflow_bp registered at /admin/email-workflows")
    except Exception:
        app.logger.exception("Failed to register email_workflow_bp")


    try:
        from app.admin.lead_campaigns_routes import lead_campaigns_bp
        app.register_blueprint(lead_campaigns_bp)  # url_prefix=/admin/lead-campaigns
        app.logger.info("lead_campaigns_bp registered at /admin/lead-campaigns")
    except Exception:
        app.logger.exception("Failed to register lead_campaigns_bp")

    try:
        from app.admin.conversations_routes import conversations_bp
        app.register_blueprint(conversations_bp)  # url_prefix=/admin/conversations
        app.logger.info("conversations_bp registered at /admin/conversations")
    except Exception:
        app.logger.exception("Failed to register conversations_bp")

    try:
        from app.admin.ml_routes import ml_admin_bp
        app.register_blueprint(ml_admin_bp)  # url_prefix=/admin/ml
        app.logger.info("ml_admin_bp registered at /admin/ml")
    except Exception:
        app.logger.exception("Failed to register ml_admin_bp")

    # --- ServiceTitan Integration (account-level) ---
    try:
        from app.admin.servicetitan_routes import servicetitan_bp
        app.register_blueprint(servicetitan_bp)  # url_prefix=/account/servicetitan
        app.logger.info("servicetitan_bp registered at /account/servicetitan")
    except Exception:
        app.logger.exception("Failed to register servicetitan_bp")

    # --- AI Usage & Budget Admin ---
    try:
        from app.admin.ai_usage_routes import ai_usage_bp
        app.register_blueprint(ai_usage_bp)  # url_prefix=/admin/ai-usage
        app.logger.info("ai_usage_bp registered at /admin/ai-usage")
    except Exception:
        app.logger.exception("Failed to register ai_usage_bp")

    # --- Ads Command Center (admin multi-account management) ---
    try:
        from app.admin.ads_command_center_routes import cc_bp
        app.register_blueprint(cc_bp)  # url_prefix=/admin/ads-command-center
        app.logger.info("cc_bp registered at /admin/ads-command-center")
    except Exception:
        app.logger.exception("Failed to register cc_bp")

    # --- Marketing Command Center ---
    try:
        from app.marketing import marketing_bp
        app.register_blueprint(marketing_bp)  # url_prefix=/account/marketing
        app.logger.info("marketing_bp registered at /account/marketing")
    except Exception:
        app.logger.exception("Failed to register marketing_bp")

    # --- CRM Webhooks (Jobber, HouseCall Pro, ServiceTitan, manual) ---------
    try:
        from app.webhooks.crm_webhooks import crm_webhooks_bp
        app.register_blueprint(crm_webhooks_bp)  # url_prefix=/api/webhooks/crm
        try:
            csrf.exempt(crm_webhooks_bp)
        except Exception as _e:
            app.logger.warning(f"Could not exempt crm_webhooks_bp from CSRF: {_e}")
        app.logger.info("crm_webhooks_bp registered at /api/webhooks/crm")
    except Exception:
        app.logger.exception("Failed to register crm_webhooks_bp")

    # --- Marketing Webhooks (Twilio, Angi, Thumbtack, Nextdoor, generic) ---
    try:
        from app.webhooks.marketing_webhooks import marketing_webhooks_bp
        app.register_blueprint(marketing_webhooks_bp)  # url_prefix=/api/webhooks
        try:
            csrf.exempt(marketing_webhooks_bp)
        except Exception as _e:
            app.logger.warning(f"Could not exempt marketing_webhooks_bp from CSRF: {_e}")
        app.logger.info("marketing_webhooks_bp registered at /api/webhooks")
    except Exception:
        app.logger.exception("Failed to register marketing_webhooks_bp")

    # --- Email Webhooks (AI auto-responses for inbound emails) -------------
    try:
        from app.email_webhooks import email_webhook_bp
        app.register_blueprint(email_webhook_bp)  # url_prefix=/api/email
        app.logger.info("email_webhook_bp registered at /api/email")
    except Exception:
        app.logger.exception("Failed to register email_webhook_bp")

    # --- Email Tracking (public endpoints for pixel and click tracking) ----
    try:
        from app.email_tracking_routes import email_tracking_bp
        app.register_blueprint(email_tracking_bp)  # url_prefix is /track
        app.logger.info("email_tracking_bp registered at /track")
    except Exception:
        app.logger.exception("Failed to register email_tracking_bp")

    # --- Page View Tracking (public endpoints for user flow analytics) -----
    try:
        from app.page_view_tracking_routes import page_view_tracking_bp
        app.register_blueprint(page_view_tracking_bp)  # url_prefix is /pv
        app.logger.info("page_view_tracking_bp registered at /pv")
    except Exception:
        app.logger.exception("Failed to register page_view_tracking_bp")

    # --- Google Ads Grader (free for all users) -----------------------------
    try:
        from app.ads_grader import ads_grader_bp
        app.register_blueprint(ads_grader_bp)  # url_prefix set in blueprint (/ads-grader)
        app.logger.info("ads_grader_bp registered at /ads-grader")
    except Exception:
        app.logger.exception("Failed to register ads_grader_bp")

    # --- Facebook Ads Grader (free for all users) -----------------------------
    try:
        from app.fb_ads_grader import fb_ads_grader_bp
        app.register_blueprint(fb_ads_grader_bp)  # url_prefix=/ads-grader/facebook
        app.logger.info("fb_ads_grader_bp registered at /ads-grader/facebook")
    except Exception:
        app.logger.exception("Failed to register fb_ads_grader_bp")

    # --- GA4 Audit (free tool) -----------------------------------------------
    try:
        from app.ga4_audit import ga4_audit_bp
        from app.models_ga4_audit import GA4AuditReport  # ensure table is created
        app.register_blueprint(ga4_audit_bp)
        app.logger.info("ga4_audit_bp registered at /ga4-audit")
    except Exception:
        app.logger.exception("Failed to register ga4_audit_bp")

    # --- Daily Tasks & Health Score ------------------------------------------
    try:
        from app.daily_tasks import daily_tasks_bp
        app.register_blueprint(daily_tasks_bp)  # url_prefix=/account/today
        app.logger.info("daily_tasks_bp registered at /account/today")
    except Exception:
        app.logger.exception("Failed to register daily_tasks_bp")

    # --- Industry Presets ----------------------------------------------------
    try:
        from app.industry_presets import industry_bp
        app.register_blueprint(industry_bp)  # url_prefix=/account/industry
        app.logger.info("industry_bp registered at /account/industry")
    except Exception:
        app.logger.exception("Failed to register industry_bp")

    # --- AI Creative Studio --------------------------------------------------
    try:
        from app.creative_studio import creative_bp
        app.register_blueprint(creative_bp)  # url_prefix=/account/creative-studio
        app.logger.info("creative_bp registered at /account/creative-studio")
    except Exception:
        app.logger.exception("Failed to register creative_bp")

    # --- Budget Forecasting --------------------------------------------------
    try:
        from app.budget_forecast import budget_forecast_bp
        app.register_blueprint(budget_forecast_bp)  # url_prefix=/account/budget-forecast
        app.logger.info("budget_forecast_bp registered at /account/budget-forecast")
    except Exception:
        app.logger.exception("Failed to register budget_forecast_bp")

    # --- Journey Builder -----------------------------------------------------
    try:
        from app.journey_builder import journey_bp
        app.register_blueprint(journey_bp)  # url_prefix=/account/journeys
        app.logger.info("journey_bp registered at /account/journeys")
    except Exception:
        app.logger.exception("Failed to register journey_bp")

    # --- Report Sharing ------------------------------------------------------
    try:
        from app.report_sharing import report_sharing_bp
        app.register_blueprint(report_sharing_bp)  # url_prefix=/account/reports (adds /share routes)
        app.logger.info("report_sharing_bp registered at /account/reports")
    except Exception:
        app.logger.exception("Failed to register report_sharing_bp")

    # --- Lead Intake (Networx / eLocal webhooks + setup) ---------------------
    try:
        from app.lead_intake import lead_intake_bp
        app.register_blueprint(lead_intake_bp)
        app.logger.info("lead_intake_bp registered")
    except Exception:
        app.logger.exception("Failed to register lead_intake_bp")

    # --- Universal Lead Inbox ------------------------------------------------
    try:
        from app.lead_inbox import lead_inbox_bp
        app.register_blueprint(lead_inbox_bp)
        app.logger.info("lead_inbox_bp registered at /account/leads")
    except Exception:
        app.logger.exception("Failed to register lead_inbox_bp")

    # --- Agent Approval (one-tap approve/reject) -----------------------------
    try:
        from app.agent_approval import agent_approval_bp
        app.register_blueprint(agent_approval_bp)
        app.logger.info("agent_approval_bp registered")
    except Exception:
        app.logger.exception("Failed to register agent_approval_bp")

    # --- Reputation Dashboard ------------------------------------------------
    try:
        from app.reputation import reputation_bp
        app.register_blueprint(reputation_bp)
        app.logger.info("reputation_bp registered at /account/reputation")
    except Exception:
        app.logger.exception("Failed to register reputation_bp")

    # --- Service Agreements (recurring maintenance plans) --------------------
    try:
        from app.agreements import agreements_bp
        app.register_blueprint(agreements_bp)
        app.logger.info("agreements_bp registered at /account/agreements")
    except Exception:
        app.logger.exception("Failed to register agreements_bp")

    # --- Daily Health Digest -------------------------------------------------
    try:
        from app.digest import digest_bp
        app.register_blueprint(digest_bp)
        app.logger.info("digest_bp registered at /account/digest")
    except Exception:
        app.logger.exception("Failed to register digest_bp")
    # --- Social Media Calendar -----------------------------------------------
    try:
        from app.social_calendar import social_calendar_bp
        app.register_blueprint(social_calendar_bp)
        app.logger.info("social_calendar_bp registered at /account/social-calendar")
    except Exception:
        app.logger.exception("Failed to register social_calendar_bp")

    # --- Market Intelligence (voice-of-customer research + ad scripts) --------
    try:
        from app.market_research import market_intel_bp
        app.register_blueprint(market_intel_bp)
        app.logger.info("market_intel_bp registered at /account/market-intel")
    except Exception:
        app.logger.exception("Failed to register market_intel_bp")

    # --- Campaign Health Triage -----------------------------------------------
    try:
        from app.campaign_health import campaign_health_bp
        app.register_blueprint(campaign_health_bp)
        app.logger.info("campaign_health_bp registered at /account/campaign-health")
    except Exception:
        app.logger.exception("Failed to register campaign_health_bp")

    # --- Social Listening (admin: crawl LI/Twitter/News, AI drafts, email approval) ---
    try:
        from app.social_listen import social_listen_bp
        from app.social_listen.models import ensure_tables as _sl_ensure_tables
        app.register_blueprint(social_listen_bp)
        with app.app_context():
            _sl_ensure_tables()
        app.logger.info("social_listen_bp registered at /admin/social-listen")
    except Exception:
        app.logger.exception("Failed to register social_listen_bp")

    # ---- Brevo email event webhooks ------------------------------------------
    try:
        from app.admin.email_webhooks import email_webhooks_bp
        app.register_blueprint(email_webhooks_bp)
        app.logger.info("email_webhooks_bp registered at /api/webhooks/brevo/email")
    except Exception:
        app.logger.exception("Failed to register email_webhooks_bp")

    # ---- Ensure universal questionnaire + profile tables exist ---------------
    try:
        from app.models import AccountProfile, AccountQuestionnaire
        with app.app_context():
            AccountProfile.ensure_table()
            AccountQuestionnaire.ensure_table()
        app.logger.info("AccountProfile / AccountQuestionnaire tables ensured")
    except Exception:
        app.logger.exception("Failed to ensure AccountProfile/AccountQuestionnaire tables")

    # ---- Apply CSRF exemptions AFTER blueprints are registered -------------
    try:
        for ep in (
            "gmb_bp.apply_suggestions",
            "gmb_bp.update_profile",
            "gmb_bp.reviews_ai_draft",
            "gmb_bp.optimize_profile_json",
            "google_bp.ads_select_customer",  # AJAX endpoint for selecting Google Ads customer
            "google_bp.ads_list_customers",   # AJAX endpoint for listing Google Ads customers
            "page_view_tracking_bp.track_pageview",   # JS fetch + sendBeacon (no CSRF token)
            "page_view_tracking_bp.update_page_time",  # navigator.sendBeacon on beforeunload
            # External webhooks — no browser session, no CSRF token
            "lead_intake_bp.networx_webhook",
            "lead_intake_bp.elocal_webhook",
            "email_webhooks.brevo_email_event",
            # Social calendar JSON endpoints (send X-CSRFToken header)
            "social_calendar_bp.post_add",
            "social_calendar_bp.post_update",
            "social_calendar_bp.post_delete",
            # ML event tracking + lead capture — sendBeacon / fetch, no CSRF token
            "api_bp.track",
            "api_bp.capture_email",
            # Market Intelligence AJAX endpoints
            "market_intel_bp.run_research",
            "market_intel_bp.generate_scripts",
        ):
            fn = app.view_functions.get(ep)
            if fn:
                csrf.exempt(fn)
        app.logger.info("CSRF exemptions applied for GMB POST endpoints")
    except Exception as e:
        app.logger.warning(f"Could not exempt GMB endpoints from CSRF: {e}")

    # ---- Request hooks (auth + impersonation) ------------------------------
    try:
        from app.auth.session_helpers import before_request_hook
        app.before_request(before_request_hook)
    except Exception:
        app.logger.exception("Failed to register before_request_hook (auth/session_helpers)")

    # ---- Post-registration safety stubs ------------------------------------
    if "reports_bp.index" not in app.view_functions:
        def _reports_index_stub():
            return (
                "<div style='padding:20px;font-family:system-ui'>"
                "<h1>Reports</h1>"
                "<p>This is a temporary page. Your reports module can replace this endpoint at "
                "<code>reports_bp.index</code>.</p>"
                "<p><a href='/account/dashboard'>Back to Dashboard</a></p>"
                "</div>", 200)
        app.add_url_rule(
            "/account/reports",
            endpoint="reports_bp.index",
            view_func=_reports_index_stub,
            methods=["GET"],
        )
        app.logger.info("Stub endpoint registered for reports_bp.index -> /account/reports")

    if "fbads_bp.leads" not in app.view_functions:
        def _fbads_leads_stub():
            return (
                "<div style='padding:20px;font-family:system-ui'>"
                "<h1>Facebook Leads</h1>"
                "<p>This is a temporary page. Your fbads module can replace this endpoint at "
                "<code>fbads_bp.leads</code>.</p>"
                "<p><a href='/account/fbads'>Back to Facebook</a></p>"
                "</div>", 200)
        app.add_url_rule(
            "/account/fbads/leads",
            endpoint="fbads_bp.leads",
            view_func=_fbads_leads_stub,
            methods=["GET"],
        )
        app.logger.info("Stub endpoint registered for fbads_bp.leads -> /account/fbads/leads")

    if "fbads_bp.optimize" not in app.view_functions:
        def _fbads_optimize_stub():
            return (
                "<div style='padding:20px;font-family:system-ui'>"
                "<h1>Facebook Optimize</h1>"
                "<p>This is a temporary page. Your fbads module can replace this endpoint at "
                "<code>fbads_bp.optimize</code>.</p>"
                "<p><a href='/account/fbads'>Back to Facebook</a></p>"
                "</div>", 200)
        app.add_url_rule(
            "/account/fbads/optimize",
            endpoint="fbads_bp.optimize",
            view_func=_fbads_optimize_stub,
            methods=["GET"],
        )
        app.logger.info("Stub endpoint registered for fbads_bp.optimize -> /account/fbads/optimize")

    # ---- Cron runner (HTTP) -------------------------------------------------
    @app.route("/__cron__/run/<name>", methods=["GET", "POST"])
    def __cron_run(name):
        if name not in ("minutely", "hourly", "daily"):
            return ("unknown task", 404)

        key = request.args.get("key") or request.headers.get("X-Cron-Key")
        if not key or key != app.config.get("CRON_SECRET", ""):
            return abort(403)

        from sqlalchemy import text as _text
        lock_key = f"cron:{name}"
        acquired = False
        try:
            with db.engine.begin() as conn:
                acquired = bool(conn.execute(_text("SELECT GET_LOCK(:k,0)"), {"k": lock_key}).scalar())
                if not acquired:
                    app.logger.info("[CRON] %s skipped (lock busy)", name)
                    return ("busy", 409)

                from app.cron_tasks import run_minutely, run_hourly, run_daily
                if name == "minutely":
                    run_minutely(app, db)
                elif name == "hourly":
                    run_hourly(app, db)
                elif name == "daily":
                    run_daily(app, db)

                app.logger.info("[CRON] %s completed", name)
                return ("ok", 200)
        finally:
            if acquired:
                try:
                    with db.engine.begin() as conn:
                        conn.execute(_text("SELECT RELEASE_LOCK(:k)"), {"k": lock_key})
                except Exception:
                    app.logger.exception("[CRON] release lock failed")

    try:
        csrf.exempt(__cron_run)
    except Exception as e:
        app.logger.warning(f"Could not exempt cron route from CSRF: {e}")

    # ---- Diagnostics --------------------------------------------------------
    @app.route("/__routes__")
    def __routes__():
        lines = []
        for rule in sorted(app.url_map.iter_rules(), key=lambda r: r.rule):
            methods = ",".join(sorted(m for m in rule.methods if m not in ("HEAD", "OPTIONS")))
            lines.append(f"{rule.rule} → {rule.endpoint} [{methods}]")
        return "<pre>" + escape("\n".join(lines)) + "</pre>"

    @app.route("/__health__")
    def __health__():
        return "ok", 200

    @app.route("/__dbcheck__")
    def __dbcheck__():
        info = {
            "connected": False, "driver": "", "database": "",
            "host": "", "port": "", "version": "", "tables_sample": []
        }
        try:
            from sqlalchemy import text as _text
            uri = app.config["SQLALCHEMY_DATABASE_URI"]
            info["driver"] = uri.split("://", 1)[0]
            with db.engine.connect() as conn:
                ver = conn.execute(_text("SELECT VERSION()")).scalar()
                info["version"] = ver
                if "://" in uri:
                    after = uri.split("://", 1)[1]
                    if "/" in after:
                        dbname = after.rsplit("/", 1)[1].split("?")[0]
                        info["database"] = dbname
                rows = conn.execute(_text("SHOW TABLES")).fetchmany(10)
                info["tables_sample"] = [r[0] for r in rows]
            info["connected"] = True
        except Exception as e:
            app.logger.exception("__dbcheck__ failed: %s", e)
        return {"ok": True, "db": info}, 200

    # ---- Flask CLI cron commands -------------------------------------------
    @app.cli.command("cron-minutely")
    def cron_minutely():
        from app.cron_tasks import run_minutely
        run_minutely(app, db)

    @app.cli.command("cron-hourly")
    def cron_hourly():
        from app.cron_tasks import run_hourly
        run_hourly(app, db)

    @app.cli.command("cron-daily")
    def cron_daily():
        from app.cron_tasks import run_daily
        run_daily(app, db)

    # ---- Health check endpoint (for load balancers / monitoring) -------------------
    @app.route('/health')
    def health_check():
        """Simple health check endpoint for load balancers and monitoring."""
        try:
            # Quick database connectivity check
            db.session.execute(db.text('SELECT 1'))
            db_status = 'ok'
        except Exception as e:
            app.logger.error(f"Health check DB error: {e}")
            db_status = 'error'

        status = {
            'status': 'healthy' if db_status == 'ok' else 'degraded',
            'database': db_status,
            'timestamp': datetime.utcnow().isoformat()
        }

        http_code = 200 if db_status == 'ok' else 503
        return jsonify(status), http_code

    # ---- Catch-all exception handler for debugging ----------------------------------
    @app.errorhandler(Exception)
    def handle_exception(e):
        import traceback
        # Don't log HTTPException (like 404, 400) - they have their own handlers
        from werkzeug.exceptions import HTTPException
        if isinstance(e, HTTPException):
            return e
        app.logger.error(f"[UNHANDLED EXCEPTION] URL: {request.url}, Method: {request.method}")
        app.logger.error(f"[EXCEPTION DETAIL] {type(e).__name__}: {e}")
        app.logger.error(f"[TRACEBACK]\n{traceback.format_exc()}")
        # Re-raise to let the 500 handler deal with it
        raise e

    # ---- CSRF error handler (friendly UX) ----------------------------------
    if CSRFError is not None:
        @app.errorhandler(CSRFError)
        def handle_csrf_error(e):
            app.logger.error(f"[CSRF ERROR] URL: {request.url}, Method: {request.method}, Referrer: {request.referrer}, Description: {getattr(e, 'description', str(e))}")

            # For AJAX/API requests, return JSON instead of redirect with flash
            if (request.headers.get('X-Requested-With') == 'XMLHttpRequest' or
                request.accept_mimetypes.best == 'application/json' or
                request.content_type == 'application/json' or
                request.is_json):
                return jsonify({
                    'success': False,
                    'error': 'CSRF token missing or invalid. Please refresh the page and try again.',
                    'csrf_error': True
                }), 400

            # For regular form submissions, flash and redirect
            flash("Your session expired or the form was invalid. Please try again.", "error")
            return redirect(request.referrer or url_for("main_bp.home"))

    # ---- General error handlers --------------------------------------------
    @app.errorhandler(400)
    def _400(err):
        """Handle 400 Bad Request errors with clean HTML page"""
        app.logger.error(f"[400 ERROR] URL: {request.url}, Method: {request.method}, Error: {err}")
        return render_template_string("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>400 Bad Request - {{ app_name }}</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css">
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            color: #333;
            margin: 0;
            padding: 0;
            display: flex;
            align-items: center;
            justify-content: center;
            min-height: 100vh;
        }
        .error-container {
            background: white;
            border-radius: 16px;
            padding: 3rem 2rem;
            max-width: 600px;
            width: 90%;
            text-align: center;
            box-shadow: 0 25px 50px -12px rgba(0,0,0,0.25);
        }
        .logo {
            font-size: 2rem;
            font-weight: 800;
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 2rem;
        }
        .error-icon {
            font-size: 5rem;
            color: #fbbf24;
            margin-bottom: 1rem;
        }
        .error-code {
            font-size: 6rem;
            font-weight: 800;
            margin: 0;
            background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            line-height: 1;
        }
        h2 {
            font-size: 1.75rem;
            margin: 1rem 0;
            color: #1f2937;
            font-weight: 700;
        }
        p {
            color: #6b7280;
            line-height: 1.6;
            margin-bottom: 2rem;
            font-size: 1.1rem;
        }
        .help-text {
            background: #f3f4f6;
            border-left: 4px solid #4f46e5;
            padding: 1rem;
            margin: 1.5rem 0;
            text-align: left;
            border-radius: 0.5rem;
        }
        .help-text strong {
            color: #1f2937;
            display: block;
            margin-bottom: 0.5rem;
        }
        .help-text ul {
            margin: 0.5rem 0 0 1.5rem;
            padding: 0;
            color: #4b5563;
        }
        .help-text li {
            margin: 0.25rem 0;
        }
        .btn {
            display: inline-block;
            padding: 0.875rem 2rem;
            background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 100%);
            color: white;
            text-decoration: none;
            border-radius: 8px;
            font-weight: 600;
            transition: all 0.2s;
            box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);
            margin: 0 0.5rem;
        }
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1);
        }
        .btn-secondary {
            background: white;
            color: #4f46e5;
            border: 2px solid #4f46e5;
        }
        .btn-secondary:hover {
            background: #f3f4f6;
        }
        .footer {
            margin-top: 2rem;
            padding-top: 1.5rem;
            border-top: 1px solid #e5e7eb;
            color: #9ca3af;
            font-size: 0.875rem;
        }
    </style>
</head>
<body>
    <div class="error-container">
        <div class="logo">{{ app_name }}</div>
        <div class="error-icon">
            <i class="fa-solid fa-triangle-exclamation"></i>
        </div>
        <div class="error-code">400</div>
        <h2>Bad Request</h2>
        <p>Oops! The request you sent couldn't be processed. This usually happens when the data format is incorrect or missing required information.</p>

        <div class="help-text">
            <strong><i class="fa-solid fa-lightbulb"></i> Common causes:</strong>
            <ul>
                <li>Missing or invalid form fields</li>
                <li>Incorrect data format</li>
                <li>Expired or invalid session</li>
            </ul>
        </div>

        <div>
            <a href="/" class="btn">
                <i class="fa-solid fa-home"></i> Return Home
            </a>
            <a href="javascript:history.back()" class="btn btn-secondary">
                <i class="fa-solid fa-arrow-left"></i> Go Back
            </a>
        </div>

        <div class="footer">
            Need help? <a href="/contact" style="color: #4f46e5; text-decoration: none;">Contact Support</a>
        </div>
    </div>
</body>
</html>
        """, app_name=app.config.get('APP_NAME', 'Grittie')), 400

    _SHTML_500 = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>500 — Something went wrong · Grittie</title>
<style>*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:linear-gradient(135deg,#4f46e5 0%,#7c3aed 100%);min-height:100vh;display:flex;align-items:center;justify-content:center;padding:1rem}.card{background:#fff;border-radius:16px;box-shadow:0 25px 50px -12px rgba(0,0,0,.35);padding:3rem 2.5rem;max-width:540px;width:100%;text-align:center}.wordmark{font-size:1.5rem;font-weight:800;background:linear-gradient(135deg,#4f46e5,#7c3aed);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;margin-bottom:2rem}.code{font-size:5rem;font-weight:800;line-height:1;color:#ef4444;margin-bottom:.5rem}h1{font-size:1.5rem;font-weight:700;color:#111827;margin-bottom:.75rem}.sub{color:#6b7280;font-size:1rem;line-height:1.6;margin-bottom:2rem}.actions{display:flex;flex-wrap:wrap;gap:.75rem;justify-content:center;margin-bottom:2rem}.btn{display:inline-flex;align-items:center;padding:.75rem 1.5rem;border-radius:8px;font-weight:600;font-size:.95rem;text-decoration:none}.btn-primary{background:linear-gradient(135deg,#4f46e5,#7c3aed);color:#fff}.btn-ghost{background:#fff;color:#4f46e5;border:2px solid #e0e7ff}.footer-note{font-size:.8rem;color:#9ca3af;padding-top:1.5rem;border-top:1px solid #f3f4f6}.footer-note a{color:#4f46e5;text-decoration:none;font-weight:600}</style>
</head><body><div class="card"><div class="wordmark">Grittie</div><div class="code">500</div>
<h1>Something went wrong on our end</h1>
<p class="sub">We hit an unexpected error. Our team has been notified automatically.<br>Your data is safe — this is a temporary hiccup.</p>
<div class="actions"><a href="/account/dashboard" class="btn btn-primary">Go to Dashboard</a><a href="javascript:history.back()" class="btn btn-ghost">Go Back</a><a href="javascript:location.reload()" class="btn btn-ghost">Try Again</a></div>
<div class="footer-note">If this keeps happening, <a href="mailto:support@grittie.io">contact support</a>.</div>
</div></body></html>"""

    _SHTML_400 = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>400 — Request Error · Grittie</title>
<style>*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:linear-gradient(135deg,#d97706 0%,#b45309 100%);min-height:100vh;display:flex;align-items:center;justify-content:center;padding:1rem}.card{background:#fff;border-radius:16px;box-shadow:0 25px 50px -12px rgba(0,0,0,.35);padding:3rem 2.5rem;max-width:540px;width:100%;text-align:center}.wordmark{font-size:1.5rem;font-weight:800;background:linear-gradient(135deg,#d97706,#b45309);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text;margin-bottom:2rem}.code{font-size:5rem;font-weight:800;line-height:1;color:#d97706;margin-bottom:.5rem}h1{font-size:1.5rem;font-weight:700;color:#111827;margin-bottom:.75rem}.sub{color:#6b7280;font-size:1rem;line-height:1.6;margin-bottom:2rem}.actions{display:flex;flex-wrap:wrap;gap:.75rem;justify-content:center;margin-bottom:2rem}.btn{display:inline-flex;align-items:center;padding:.75rem 1.5rem;border-radius:8px;font-weight:600;font-size:.95rem;text-decoration:none}.btn-primary{background:linear-gradient(135deg,#d97706,#b45309);color:#fff}.btn-ghost{background:#fff;color:#d97706;border:2px solid #fde68a}.footer-note{font-size:.8rem;color:#9ca3af;padding-top:1.5rem;border-top:1px solid #f3f4f6}.footer-note a{color:#d97706;text-decoration:none;font-weight:600}</style>
</head><body><div class="card"><div class="wordmark">Grittie</div><div class="code">400</div>
<h1>Request timed out or was invalid</h1>
<p class="sub">The request couldn't be completed — it may have timed out or contained invalid data. Try again or head back to the dashboard.</p>
<div class="actions"><a href="/account/dashboard" class="btn btn-primary">Go to Dashboard</a><a href="javascript:history.back()" class="btn btn-ghost">Go Back</a></div>
<div class="footer-note">If this keeps happening, <a href="mailto:support@grittie.io">contact support</a>.</div>
</div></body></html>"""

    _SHTML_404 = """<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>404 — Page Not Found · Grittie</title>
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;background:#fff;min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:2rem 1rem;text-align:center}
.ghost{font-size:min(22vw,15rem);font-weight:900;line-height:1;color:#f1f2f4;letter-spacing:-.04em;user-select:none;position:relative}
.icon-wrap{position:absolute;inset:0;display:flex;align-items:center;justify-content:center}
.icon-box{width:4rem;height:4rem;border-radius:1rem;background:#4f46e5;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 25px rgba(79,70,229,.35)}
.icon-box svg{width:2rem;height:2rem;color:#fff;stroke:currentColor}
h1{font-size:1.6rem;font-weight:800;color:#111827;margin:.75rem 0 .5rem}
.sub{color:#6b7280;font-size:1rem;line-height:1.6;max-width:420px;margin:0 auto 1.75rem}
.links{display:grid;grid-template-columns:1fr 1fr;gap:.6rem;width:100%;max-width:420px;margin-bottom:1.5rem}
@media(max-width:400px){.links{grid-template-columns:1fr}}
.link{display:flex;align-items:center;gap:.6rem;padding:.75rem 1rem;border:1px solid #e5e7eb;border-radius:.75rem;text-decoration:none;color:#374151;font-size:.85rem;font-weight:600;transition:border-color .15s,box-shadow .15s}
.link:hover{border-color:#a5b4fc;box-shadow:0 2px 8px rgba(79,70,229,.1)}
.link-icon{width:2rem;height:2rem;border-radius:.5rem;background:#ede9fe;display:flex;align-items:center;justify-content:center;flex-shrink:0}
.link-icon svg{width:1rem;height:1rem;stroke:#4f46e5}
.link-label{font-size:.75rem;color:#9ca3af;font-weight:400}
.cta{margin-top:1.5rem;background:linear-gradient(135deg,#ede9fe 0%,#f5f3ff 100%);border:1px solid #c4b5fd;border-radius:1.25rem;padding:1.5rem;max-width:420px;width:100%}
.cta-badge{display:inline-flex;align-items:center;gap:.35rem;background:#ede9fe;color:#4f46e5;font-size:.7rem;font-weight:700;padding:.25rem .75rem;border-radius:999px;margin-bottom:.6rem;text-transform:uppercase;letter-spacing:.05em}
.cta h2{font-size:1.1rem;font-weight:800;color:#111827;margin-bottom:.4rem}
.cta p{font-size:.85rem;color:#6b7280;line-height:1.55;margin-bottom:1rem}
.cta-btns{display:flex;flex-wrap:wrap;gap:.5rem;justify-content:center}
.btn{display:inline-flex;align-items:center;gap:.4rem;padding:.6rem 1.2rem;border-radius:.65rem;font-size:.85rem;font-weight:700;text-decoration:none;transition:opacity .15s}
.btn-primary{background:#4f46e5;color:#fff}
.btn-primary:hover{opacity:.88}
.btn-ghost{background:#fff;color:#4f46e5;border:1.5px solid #c4b5fd}
.btn-ghost:hover{border-color:#4f46e5}
.path{font-size:.7rem;color:#d1d5db;font-family:monospace;margin-top:2rem}
</style>
</head>
<body>
  <div class="ghost">404
    <div class="icon-wrap">
      <div class="icon-box">
        <svg fill="none" viewBox="0 0 24 24" stroke-width="1.5"><path stroke-linecap="round" stroke-linejoin="round" d="M9.879 7.519c1.171-1.025 3.071-1.025 4.242 0 1.172 1.025 1.172 2.687 0 3.712-.203.179-.43.326-.67.442-.745.361-1.45.999-1.45 1.827v.75M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Zm-9 5.25h.008v.008H12v-.008Z"/></svg>
      </div>
    </div>
  </div>

  <h1>We lost this page</h1>
  <p class="sub">It may have moved or the link might be wrong. Try one of the options below.</p>

  <div class="links">
    <a href="/" class="link">
      <div class="link-icon"><svg fill="none" viewBox="0 0 24 24" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="m2.25 12 8.954-8.955c.44-.439 1.152-.439 1.591 0L21.75 12M4.5 9.75v10.125c0 .621.504 1.125 1.125 1.125H9.75v-4.875c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125V21h4.125c.621 0 1.125-.504 1.125-1.125V9.75M8.25 21h8.25"/></svg></div>
      <div><div>Home</div><div class="link-label">Grittie overview</div></div>
    </a>
    <a href="/account/dashboard" class="link">
      <div class="link-icon"><svg fill="none" viewBox="0 0 24 24" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M3.75 6A2.25 2.25 0 0 1 6 3.75h2.25A2.25 2.25 0 0 1 10.5 6v2.25a2.25 2.25 0 0 1-2.25 2.25H6a2.25 2.25 0 0 1-2.25-2.25V6ZM3.75 15.75A2.25 2.25 0 0 1 6 13.5h2.25a2.25 2.25 0 0 1 2.25 2.25V18a2.25 2.25 0 0 1-2.25 2.25H6A2.25 2.25 0 0 1 3.75 18v-2.25ZM13.5 6a2.25 2.25 0 0 1 2.25-2.25H18A2.25 2.25 0 0 1 20.25 6v2.25A2.25 2.25 0 0 1 18 10.5h-2.25a2.25 2.25 0 0 1-2.25-2.25V6ZM13.5 15.75a2.25 2.25 0 0 1 2.25-2.25H18a2.25 2.25 0 0 1 2.25 2.25V18A2.25 2.25 0 0 1 18 20.25h-2.25A2.25 2.25 0 0 1 13.5 18v-2.25Z"/></svg></div>
      <div><div>Dashboard</div><div class="link-label">Your account</div></div>
    </a>
    <a href="/pricing" class="link">
      <div class="link-icon"><svg fill="none" viewBox="0 0 24 24" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M12 6v12m-3-2.818.879.659c1.171.879 3.07.879 4.242 0 1.172-.879 1.172-2.303 0-3.182C13.536 12.219 12.768 12 12 12c-.725 0-1.45-.22-2.003-.659-1.106-.879-1.106-2.303 0-3.182s2.9-.879 4.006 0l.415.33M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0Z"/></svg></div>
      <div><div>Pricing</div><div class="link-label">Plans &amp; what's included</div></div>
    </a>
    <a href="/contact" class="link">
      <div class="link-icon"><svg fill="none" viewBox="0 0 24 24" stroke-width="2"><path stroke-linecap="round" stroke-linejoin="round" d="M21.75 6.75v10.5a2.25 2.25 0 0 1-2.25 2.25h-15a2.25 2.25 0 0 1-2.25-2.25V6.75m19.5 0A2.25 2.25 0 0 0 19.5 4.5h-15a2.25 2.25 0 0 0-2.25 2.25m19.5 0v.243a2.25 2.25 0 0 1-1.07 1.916l-7.5 4.615a2.25 2.25 0 0 1-2.36 0L3.32 8.91a2.25 2.25 0 0 1-1.07-1.916V6.75"/></svg></div>
      <div><div>Contact</div><div class="link-label">Get in touch</div></div>
    </a>
  </div>

  <div class="cta">
    <div class="cta-badge">&#10024; While you're here</div>
    <h2>Win more jobs with smarter marketing</h2>
    <p>Grittie connects your Google Ads, Analytics, and Search Console in one place — with AI that tells you exactly what's working and what to fix.</p>
    <div class="cta-btns">
      <a href="/pricing" class="btn btn-primary">See plans &amp; pricing &#8594;</a>
      <a href="/contact" class="btn btn-ghost">Talk to us</a>
    </div>
  </div>

</body></html>"""

    @app.errorhandler(404)
    def _404(err):
        """Handle 404 Not Found errors with branded template."""
        # LiteSpeed ErrorDocument subrequests: serve branded page directly
        if request.path == '/500.shtml':
            return _SHTML_500, 200, {'Content-Type': 'text/html; charset=utf-8'}
        if request.path == '/400.shtml':
            return _SHTML_400, 200, {'Content-Type': 'text/html; charset=utf-8'}
        if request.path == '/404.shtml':
            return _SHTML_404, 200, {'Content-Type': 'text/html; charset=utf-8'}
        app.logger.warning(
            "[404 ERROR] URL: %s, Method: %s, PATH_INFO: %r, SCRIPT_NAME: %r",
            request.url, request.method,
            request.environ.get("PATH_INFO"),
            request.environ.get("SCRIPT_NAME"),
        )
        try:
            return render_template("404.html"), 404
        except Exception:
            return "<h1>404 — Page not found</h1><a href='/'>Home</a>", 404

    @app.errorhandler(500)
    def _500(err):
        """Handle 500 Internal Server Error with branded template."""
        import traceback
        app.logger.error(f"[500 ERROR] URL: {request.url}, Method: {request.method}, Error: {err}")
        app.logger.error(f"[500 TRACEBACK]\n{traceback.format_exc()}")
        try:
            return render_template("500.html"), 500
        except Exception:
            return "<h1>500 — Server error</h1><a href='/'>Home</a>", 500

    @app.errorhandler(Exception)
    def _handle_exception(err):
        """Catch-all exception handler"""
        app.logger.exception("Unhandled exception")
        from werkzeug.exceptions import HTTPException
        if isinstance(err, HTTPException):
            return err
        return _500(err)

    @app.route('/400.shtml')
    @app.route('/404.shtml')
    @app.route('/500.shtml')
    def _serve_shtml_error_page():
        """Serve static error pages for LiteSpeed ErrorDocument redirects.
        LiteSpeed treats .shtml as SSI and proxies to Flask instead of serving
        the file directly, so we handle these URLs explicitly."""
        import os as _os
        webroot = _os.path.dirname(_os.path.dirname(_os.path.dirname(__file__)))
        fname = request.path.lstrip('/')
        fpath = _os.path.join(webroot, fname)
        try:
            with open(fpath) as _f:
                return _f.read(), 200, {'Content-Type': 'text/html; charset=utf-8'}
        except OSError:
            return '', 204

    @app.context_processor
    def inject_app_and_config():
        from flask import current_app
        return {"app": current_app, "config": current_app.config}

    # ---- Register CLI commands ---------------------------------------------
    try:
        from app.commands import register_commands
        register_commands(app)
        app.logger.info("CLI commands registered (run-agents)")
    except Exception as e:
        app.logger.warning(f"Failed to register CLI commands: {e}")

    # ---- Initialize Background Scheduler -----------------------------------
    try:
        from app.background_jobs import init_scheduler
        init_scheduler(app)
        app.logger.info("Background job scheduler initialized")
    except Exception as e:
        app.logger.warning(f"Failed to initialize scheduler: {e}")

    # ---- Serve favicon from root so browsers find it without HTML parsing ----
    from flask import send_from_directory
    @app.route('/favicon.ico')
    def favicon():
        return send_from_directory(
            _os.path.join(app.static_folder, 'brand'),
            'favicon.ico',
            mimetype='image/vnd.microsoft.icon',
        )

    return app


# WSGI callable for Passenger/cPanel (or any WSGI server)
application = create_app()
