-- Grittie 3-step global cold email sequence
-- Global = campaign_id IS NULL → applies to ALL campaigns with no campaign-specific sequence
-- Run once on production MySQL:
--   mysql -u <user> -p <dbname> < INSERT_GRITTIE_SEQUENCES.sql
--
-- Safe: does nothing if global steps already exist.

SET @existing = (SELECT COUNT(*) FROM email_sequences WHERE campaign_id IS NULL);

-- Only insert when no global steps exist yet
INSERT INTO email_sequences
  (campaign_id, step_number, name, subject, body_html, body_text, delay_days, is_active, created_at, updated_at)
SELECT
  NULL,
  1,
  'Step 1 — Intro',
  '{{company_name}} — are your ads actually bringing in calls?',
  '<p style="margin:0 0 1em 0">Hi {{decision_maker_name}},</p>
<p style="margin:0 0 1em 0">I noticed {{company_name}} is running ads in {{location}} — wanted to reach out because we work specifically with {{service_type}} businesses that feel like they''re paying Google but not sure if it''s really working.</p>
<p style="margin:0 0 1em 0">Grittie is an AI-powered ad management platform built for home service companies. For $7/month you get:</p>
<p style="margin:0 0 1em 0">• Automatic bid and keyword adjustments every day<br>
• Instant alerts when something''s hurting your results<br>
• A clear view of which ads are driving real calls vs. wasted spend</p>
<p style="margin:0 0 1em 0">Most of the businesses we work with were overpaying by 20–40% before they connected. At $7/month it''s basically free to find out if that''s happening to you.</p>
<p style="margin:0 0 1em 0">If you''d like to take a look, you can start here: <a href="https://grittie.io/start/">https://grittie.io/start/</a></p>
<p style="margin:0 0 1em 0">No contracts. Cancel anytime.</p>
<p style="margin:0 0 0 0">— Brian<br>
Grittie | AI Ad Management for Home Services<br>
grittie.io</p>',
  'Hi {{decision_maker_name}},

I noticed {{company_name}} is running ads in {{location}} — wanted to reach out because we work specifically with {{service_type}} businesses that feel like they''re paying Google but not sure if it''s really working.

Grittie is an AI-powered ad management platform built for home service companies. For $7/month you get:

• Automatic bid and keyword adjustments every day
• Instant alerts when something''s hurting your results
• A clear view of which ads are driving real calls vs. wasted spend

Most of the businesses we work with were overpaying by 20–40% before they connected. At $7/month it''s basically free to find out if that''s happening to you.

If you''d like to take a look, you can start here: https://grittie.io/start/

No contracts. Cancel anytime.

— Brian
Grittie | AI Ad Management for Home Services
grittie.io',
  0,
  1,
  NOW(),
  NOW()
WHERE @existing = 0;

INSERT INTO email_sequences
  (campaign_id, step_number, name, subject, body_html, body_text, delay_days, is_active, created_at, updated_at)
SELECT
  NULL,
  2,
  'Step 2 — Follow-up',
  'Still thinking it over, {{decision_maker_name}}?',
  '<p style="margin:0 0 1em 0">Hey {{decision_maker_name}},</p>
<p style="margin:0 0 1em 0">Just following up on my note from a few days ago about {{company_name}}''s ad performance.</p>
<p style="margin:0 0 1em 0">I know running a {{service_type}} business keeps you busy — this isn''t meant to add to your to-do list. That''s the whole point of Grittie: once you connect your Google Ads account, the AI handles the daily optimization automatically. You just watch the results improve.</p>
<p style="margin:0 0 1em 0">A few things businesses like yours told us before they signed up:</p>
<p style="margin:0 0 1em 0"><strong>"I didn''t know if my ads were even working."</strong><br>
→ Grittie shows you exactly which keywords and times of day are driving real calls.</p>
<p style="margin:0 0 1em 0"><strong>"My agency charges too much for too little."</strong><br>
→ At $7/mo, we''re not trying to replace your agency — we''re making sure the work is actually getting done every single day.</p>
<p style="margin:0 0 1em 0"><strong>"I''m not technical."</strong><br>
→ Setup takes about 5 minutes. We walk you through it.</p>
<p style="margin:0 0 1em 0">If this sounds useful: <a href="https://grittie.io/start/">https://grittie.io/start/</a></p>
<p style="margin:0 0 0 0">— Brian<br>
Grittie</p>',
  'Hey {{decision_maker_name}},

Just following up on my note from a few days ago about {{company_name}}''s ad performance.

I know running a {{service_type}} business keeps you busy — this isn''t meant to add to your to-do list. That''s the whole point of Grittie: once you connect your Google Ads account, the AI handles the daily optimization automatically. You just watch the results improve.

A few things businesses like yours told us before they signed up:

"I didn''t know if my ads were even working."
→ Grittie shows you exactly which keywords and times of day are driving real calls.

"My agency charges too much for too little."
→ At $7/mo, we''re not trying to replace your agency — we''re making sure the work is actually getting done every single day.

"I''m not technical."
→ Setup takes about 5 minutes. We walk you through it.

If this sounds useful: https://grittie.io/start/

— Brian
Grittie',
  3,
  1,
  NOW(),
  NOW()
WHERE @existing = 0;

INSERT INTO email_sequences
  (campaign_id, step_number, name, subject, body_html, body_text, delay_days, is_active, created_at, updated_at)
SELECT
  NULL,
  3,
  'Step 3 — Last chance',
  'Last note — {{company_name}}',
  '<p style="margin:0 0 1em 0">Hi {{decision_maker_name}},</p>
<p style="margin:0 0 1em 0">I''ll keep this short — this is my last note.</p>
<p style="margin:0 0 1em 0">If your Google Ads for {{company_name}} are performing exactly how you want them to, that''s great. No need to reply.</p>
<p style="margin:0 0 1em 0">But if there''s any doubt — if you''ve ever looked at your ad spend and wondered where the calls went — Grittie is worth 5 minutes of your time.</p>
<p style="margin:0 0 1em 0">$7/month. AI-managed. No agency markup. Built for {{service_type}} businesses in {{location}} and everywhere else.</p>
<p style="margin:0 0 1em 0">→ <a href="https://grittie.io/start/">https://grittie.io/start/</a></p>
<p style="margin:0 0 0 0">Wishing you a full calendar,<br>
Brian<br>
Grittie | grittie.io</p>',
  'Hi {{decision_maker_name}},

I''ll keep this short — this is my last note.

If your Google Ads for {{company_name}} are performing exactly how you want them to, that''s great. No need to reply.

But if there''s any doubt — if you''ve ever looked at your ad spend and wondered where the calls went — Grittie is worth 5 minutes of your time.

$7/month. AI-managed. No agency markup. Built for {{service_type}} businesses in {{location}} and everywhere else.

→ https://grittie.io/start/

Wishing you a full calendar,
Brian
Grittie | grittie.io',
  5,
  1,
  NOW(),
  NOW()
WHERE @existing = 0;

SELECT CONCAT('Inserted: ', ROW_COUNT(), ' row(s). Total global steps: ',
  (SELECT COUNT(*) FROM email_sequences WHERE campaign_id IS NULL)) AS result;
