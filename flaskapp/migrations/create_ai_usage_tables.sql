-- AI token usage tracking and per-plan budget configuration
-- Run once against the production database

CREATE TABLE IF NOT EXISTS ai_usage_logs (
    id              BIGINT         NOT NULL AUTO_INCREMENT PRIMARY KEY,
    created_at      DATETIME       NOT NULL DEFAULT NOW(),
    account_id      INT            NULL,
    user_id         INT            NULL,
    feature         VARCHAR(80)    NOT NULL DEFAULT 'general',
    provider        VARCHAR(32)    NOT NULL DEFAULT 'anthropic',
    model           VARCHAR(80)    NOT NULL DEFAULT '',
    input_tokens    INT            NOT NULL DEFAULT 0,
    output_tokens   INT            NOT NULL DEFAULT 0,
    cost_usd        FLOAT          NOT NULL DEFAULT 0.0,
    prompt_snippet  TEXT           NULL,
    INDEX idx_ai_usage_account  (account_id),
    INDEX idx_ai_usage_user     (user_id),
    INDEX idx_ai_usage_created  (created_at),
    INDEX idx_ai_usage_feature  (feature)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS ai_budget_configs (
    id                      INT          NOT NULL AUTO_INCREMENT PRIMARY KEY,
    plan                    VARCHAR(50)  NOT NULL,
    monthly_input_tokens    BIGINT       NOT NULL DEFAULT 0,
    monthly_output_tokens   BIGINT       NOT NULL DEFAULT 0,
    monthly_cost_limit_usd  FLOAT        NOT NULL DEFAULT 0.0,
    preferred_model         VARCHAR(80)  NOT NULL DEFAULT '',
    max_tokens_per_call     INT          NOT NULL DEFAULT 0,
    enforce                 TINYINT(1)   NOT NULL DEFAULT 0,
    updated_at              DATETIME     NOT NULL DEFAULT NOW() ON UPDATE NOW(),
    UNIQUE KEY uq_plan (plan)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Seed default budget rows (safe to re-run; INSERT IGNORE skips duplicates)
INSERT IGNORE INTO ai_budget_configs
    (plan, monthly_input_tokens, monthly_output_tokens, monthly_cost_limit_usd, preferred_model, max_tokens_per_call, enforce)
VALUES
    ('free',        50000,   20000,  0.10, 'claude-haiku-5-5',  500,  0),
    ('ai_only',     1000000, 250000, 3.00, 'claude-haiku-5-5',  1500, 0),
    ('ai_creative', 1000000, 250000, 4.50, 'claude-haiku-5-5',  1500, 0),
    ('ai_human',    3000000, 750000, 8.00, 'claude-sonnet-4-6', 2000, 0);
