# app/models_wp.py
from datetime import datetime
from app import db
from sqlalchemy.sql import func

class WPSite(db.Model):
    __tablename__ = "wp_sites"
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, nullable=True, index=True)
    base_url = db.Column(db.String(255), nullable=False)
    username = db.Column(db.String(190), nullable=False)
    app_password = db.Column(db.String(255), nullable=False)
    default_category = db.Column(db.String(191))
    default_tag = db.Column(db.String(191))
    autopilot_enabled = db.Column(db.Boolean, default=False, nullable=False)
    autopilot_daily_new = db.Column(db.Integer, default=1, nullable=False)
    autopilot_daily_refresh = db.Column(db.Integer, default=1, nullable=False)
    autopilot_require_approval = db.Column(db.Boolean, default=True, nullable=False)
    brand_voice = db.Column(db.Text, nullable=True)
    brand_avoid = db.Column(db.Text, nullable=True)
    content_language = db.Column(db.String(10), nullable=True, default="en")
    created_at = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime)

    @classmethod
    def ensure_columns(cls):
        """Add account_id column to wp_sites if it doesn't exist yet."""
        from sqlalchemy import text, inspect as sa_inspect
        from app import db as _db
        try:
            insp = sa_inspect(_db.engine)
            existing = [c["name"] for c in insp.get_columns("wp_sites")]
            if "account_id" not in existing:
                _db.session.execute(text(
                    "ALTER TABLE wp_sites ADD COLUMN account_id INT NULL"
                ))
                _db.session.commit()
            if "brand_voice" not in existing:
                _db.session.execute(text(
                    "ALTER TABLE wp_sites ADD COLUMN brand_voice TEXT NULL"
                ))
                _db.session.commit()
            if "brand_avoid" not in existing:
                _db.session.execute(text(
                    "ALTER TABLE wp_sites ADD COLUMN brand_avoid TEXT NULL"
                ))
                _db.session.commit()
            if "content_language" not in existing:
                _db.session.execute(text(
                    "ALTER TABLE wp_sites ADD COLUMN content_language VARCHAR(10) NULL DEFAULT 'en'"
                ))
                _db.session.commit()
        except Exception:
            try:
                _db.session.rollback()
            except Exception:
                pass


class WPJob(db.Model):
    __tablename__ = "wp_jobs"
    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey("wp_sites.id"), nullable=False)
    kind = db.Column(db.String(32), nullable=False)  # 'publish' or 'refresh'
    payload = db.Column(db.JSON, nullable=False, default={})  # title/html/meta/etc OR post_id/changes
    run_at = db.Column(db.DateTime, nullable=True)  # when to run (null = ASAP)
    status = db.Column(db.String(32), nullable=False, default="queued")  # queued|running|done|error
    last_error = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

class WPLog(db.Model):
    __tablename__ = "wp_logs"
    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey("wp_sites.id"), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey("wp_jobs.id"), nullable=True)
    level = db.Column(db.String(16), default="info", nullable=False)  # info|warn|error
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class WPSiteProfile(db.Model):
    """Business profile for a WordPress site — powers SEO optimization context."""
    __tablename__ = "wp_site_profiles"
    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey("wp_sites.id"), unique=True, nullable=False, index=True)
    account_id = db.Column(db.Integer, nullable=True, index=True)

    business_name = db.Column(db.String(255))
    industry = db.Column(db.String(100))
    business_type = db.Column(db.String(50))  # 'local','national','ecommerce','saas'
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    country = db.Column(db.String(10), default="US")
    service_areas = db.Column(db.JSON)          # list[str]
    primary_services = db.Column(db.JSON)       # list[str]
    unique_value_prop = db.Column(db.Text)
    target_audience = db.Column(db.Text)
    primary_goal = db.Column(db.String(50))     # 'leads','sales','awareness','traffic'
    conversion_actions = db.Column(db.JSON)     # list[str]
    seed_keywords = db.Column(db.JSON)          # list[str]
    excluded_topics = db.Column(db.Text)
    top_competitors = db.Column(db.JSON)        # list[str] urls/names
    content_tone = db.Column(db.String(50))     # 'professional','friendly','casual','technical'

    completeness_pct = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    @classmethod
    def ensure_table(cls):
        from sqlalchemy import text, inspect as sa_inspect
        from app import db as _db
        try:
            sa_inspect(_db.engine).get_columns("wp_site_profiles")
        except Exception:
            try:
                _db.session.execute(text("""
                    CREATE TABLE IF NOT EXISTS wp_site_profiles (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        site_id INT NOT NULL UNIQUE,
                        account_id INT,
                        business_name VARCHAR(255),
                        industry VARCHAR(100),
                        business_type VARCHAR(50),
                        city VARCHAR(100),
                        state VARCHAR(100),
                        country VARCHAR(10) DEFAULT 'US',
                        service_areas JSON,
                        primary_services JSON,
                        unique_value_prop TEXT,
                        target_audience TEXT,
                        primary_goal VARCHAR(50),
                        conversion_actions JSON,
                        seed_keywords JSON,
                        excluded_topics TEXT,
                        top_competitors JSON,
                        content_tone VARCHAR(50),
                        completeness_pct INT DEFAULT 0,
                        created_at DATETIME DEFAULT NOW(),
                        updated_at DATETIME DEFAULT NOW() ON UPDATE NOW()
                    )
                """))
                _db.session.commit()
            except Exception:
                _db.session.rollback()

    def compute_completeness(self) -> int:
        fields = [
            self.business_name, self.industry, self.business_type,
            self.primary_services, self.unique_value_prop, self.target_audience,
            self.primary_goal, self.seed_keywords, self.content_tone,
        ]
        filled = sum(1 for f in fields if f)
        pct = int(filled / len(fields) * 100)
        self.completeness_pct = pct
        return pct


class WPQuestionnaire(db.Model):
    """Rolling questionnaire session — contextual questions sent to users by email."""
    __tablename__ = "wp_questionnaires"
    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey("wp_sites.id"), nullable=False, index=True)
    account_id = db.Column(db.Integer, nullable=True, index=True)

    context_type = db.Column(db.String(50))   # 'onboarding','page_creation','meta_opt','keyword_strategy','content_refresh'
    context_data = db.Column(db.JSON)          # extra context (url, keyword, etc.)
    questions = db.Column(db.JSON)             # list[{id,question,type,options,required}]
    answers = db.Column(db.JSON, default=dict) # {question_id: answer}

    status = db.Column(db.String(20), default="pending")  # pending|sent|partial|complete|skipped
    token = db.Column(db.String(64), unique=True, nullable=False)

    email_to = db.Column(db.String(255))
    email_sent_at = db.Column(db.DateTime)
    answered_at = db.Column(db.DateTime)

    pending_action = db.Column(db.String(100))  # action to run after answers
    pending_action_data = db.Column(db.JSON)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @classmethod
    def ensure_table(cls):
        from sqlalchemy import text, inspect as sa_inspect
        from app import db as _db
        try:
            sa_inspect(_db.engine).get_columns("wp_questionnaires")
        except Exception:
            try:
                _db.session.execute(text("""
                    CREATE TABLE IF NOT EXISTS wp_questionnaires (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        site_id INT NOT NULL,
                        account_id INT,
                        context_type VARCHAR(50),
                        context_data JSON,
                        questions JSON,
                        answers JSON,
                        status VARCHAR(20) DEFAULT 'pending',
                        token VARCHAR(64) UNIQUE NOT NULL,
                        email_to VARCHAR(255),
                        email_sent_at DATETIME,
                        answered_at DATETIME,
                        pending_action VARCHAR(100),
                        pending_action_data JSON,
                        created_at DATETIME DEFAULT NOW(),
                        INDEX idx_site (site_id),
                        INDEX idx_token (token)
                    )
                """))
                _db.session.commit()
            except Exception:
                _db.session.rollback()


class KeywordRankSnapshot(db.Model):
    __tablename__ = 'wp_keyword_rank_snapshots'
    id = db.Column(db.BigInteger, primary_key=True, autoincrement=True)
    account_id = db.Column(db.Integer, db.ForeignKey('accounts.id'), nullable=False, index=True)
    wp_site_id = db.Column(db.Integer, nullable=True)  # FK to wp_sites if multi-site
    url = db.Column(db.String(512), nullable=False)
    keyword = db.Column(db.String(255), nullable=False)
    position = db.Column(db.Numeric(6, 2))   # Google's average position
    impressions = db.Column(db.Integer)
    clicks = db.Column(db.Integer)
    ctr = db.Column(db.Numeric(6, 4))
    snapshot_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (
        db.UniqueConstraint('account_id', 'url', 'keyword', 'snapshot_date', name='uq_kw_snapshot'),
    )
