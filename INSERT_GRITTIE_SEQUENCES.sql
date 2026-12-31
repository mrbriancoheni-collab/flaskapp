-- Grittie 4-step global cold email sequence
-- Global = campaign_id IS NULL → applies to ALL campaigns with no campaign-specific sequence
-- Run once on production MySQL:
--   mysql -u <user> -p <dbname> < INSERT_GRITTIE_SEQUENCES.sql
--
-- Safe: does nothing if global steps already exist.
-- To re-run: DELETE FROM email_sequences WHERE campaign_id IS NULL; then run again.

SET @existing = (SELECT COUNT(*) FROM email_sequences WHERE campaign_id IS NULL);

-- ── Step 1: Wasted spend opener ──────────────────────────────────────────────
INSERT INTO email_sequences
  (campaign_id, step_number, name, subject, body_html, body_text, delay_days, is_active, created_at, updated_at)
SELECT NULL, 1,
  'Step 1 — Wasted Spend',
  '{{company_name}} — how much of your ad budget is wasted right now?',
  '<p style="margin:0 0 1em 0">Hi {{decision_maker_name}},</p>
<p style="margin:0 0 1em 0">Quick question: do you actually know how much of your Google Ads budget is going to clicks that never become calls?</p>
<p style="margin:0 0 1em 0">For most {{service_type}} businesses, the answer is 20–40%. Broad match keywords, bad placements, clicks at 2am, competitors clicking your ads — it adds up fast, and most business owners don''t find out until they''re already over budget with nothing to show for it.</p>
<p style="margin:0 0 1em 0">Grittie was built specifically for this problem. It monitors your {{service_type}} campaigns daily, automatically pauses waste, and shifts your budget toward what''s actually generating calls — all for $7/month.</p>
<p style="margin:0 0 1em 0">No agency. No contracts. No guessing.</p>
<p style="margin:0 0 1em 0">If you want to see where {{company_name}}''s budget is leaking, it takes about 5 minutes to connect:<br>
<a href="https://grittie.io/start/">https://grittie.io/start/</a></p>
<p style="margin:0 0 0 0">— Brian<br>
Grittie | AI Ad Management for Home Services<br>
grittie.io</p>',
  'Hi {{decision_maker_name}},

Quick question: do you actually know how much of your Google Ads budget is going to clicks that never become calls?

For most {{service_type}} businesses, the answer is 20–40%. Broad match keywords, bad placements, clicks at 2am, competitors clicking your ads — it adds up fast, and most business owners don''t find out until they''re already over budget with nothing to show for it.

Grittie was built specifically for this problem. It monitors your {{service_type}} campaigns daily, automatically pauses waste, and shifts your budget toward what''s actually generating calls — all for $7/month.

No agency. No contracts. No guessing.

If you want to see where {{company_name}}''s budget is leaking, it takes about 5 minutes to connect:
https://grittie.io/start/

— Brian
Grittie | AI Ad Management for Home Services
grittie.io',
  0, 1, NOW(), NOW()
WHERE @existing = 0;

-- ── Step 2: Broad intro ───────────────────────────────────────────────────────
INSERT INTO email_sequences
  (campaign_id, step_number, name, subject, body_html, body_text, delay_days, is_active, created_at, updated_at)
SELECT NULL, 2,
  'Step 2 — Intro',
  '{{company_name}} — are your ads actually bringing in calls?',
  '<p style="margin:0 0 1em 0">Hi {{decision_maker_name}},</p>
<p style="margin:0 0 1em 0">I noticed {{company_name}} is running ads in {{location}} — wanted to reach out because we work specifically with {{service_type}} businesses that feel like they''re paying Google but not sure if it''s really working.</p>
<p style="margin:0 0 1em 0">Grittie is an AI-powered ad management platform built for home service companies. For $7/month you get:</p>
<p style="margin:0 0 1em 0">• Automatic bid and keyword adjustments every day<br>
• Instant alerts when something''s hurting your results<br>
• A clear view of which ads are driving real calls vs. wasted spend</p>
<p style="margin:0 0 1em 0">Most of the businesses we work with were overpaying by 20–40% before they connected. At $7/month it''s basically free to find out if that''s happening to you.</p>
<p style="margin:0 0 1em 0">If you''d like to take a look: <a href="https://grittie.io/start/">https://grittie.io/start/</a></p>
<p style="margin:0 0 0 0">No contracts. Cancel anytime.<br><br>— Brian<br>Grittie | grittie.io</p>',
  'Hi {{decision_maker_name}},

I noticed {{company_name}} is running ads in {{location}} — wanted to reach out because we work specifically with {{service_type}} businesses that feel like they''re paying Google but not sure if it''s really working.

Grittie is an AI-powered ad management platform built for home service companies. For $7/month you get:

• Automatic bid and keyword adjustments every day
• Instant alerts when something''s hurting your results
• A clear view of which ads are driving real calls vs. wasted spend

Most of the businesses we work with were overpaying by 20–40% before they connected. At $7/month it''s basically free to find out if that''s happening to you.

If you''d like to take a look: https://grittie.io/start/

No contracts. Cancel anytime.

— Brian
Grittie | grittie.io',
  3, 1, NOW(), NOW()
WHERE @existing = 0;

-- ── Step 3: Follow-up / objection handling ────────────────────────────────────
INSERT INTO email_sequences
  (campaign_id, step_number, name, subject, body_html, body_text, delay_days, is_active, created_at, updated_at)
SELECT NULL, 3,
  'Step 3 — Follow-up',
  'Still thinking it over, {{decision_maker_name}}?',
  '<p style="margin:0 0 1em 0">Hey {{decision_maker_name}},</p>
<p style="margin:0 0 1em 0">Just following up on my last note about {{company_name}}''s ad performance.</p>
<p style="margin:0 0 1em 0">I know running a {{service_type}} business keeps you busy — this isn''t meant to add to your to-do list. That''s the whole point of Grittie: once you connect your Google Ads account, the AI handles the daily optimization automatically. You just watch the results improve.</p>
<p style="margin:0 0 1em 0">A few things businesses like yours told us before they signed up:</p>
<p style="margin:0 0 1em 0"><strong>"I didn''t know if my ads were even working."</strong><br>
→ Grittie shows you exactly which keywords and times of day are driving real calls.</p>
<p style="margin:0 0 1em 0"><strong>"My agency charges too much for too little."</strong><br>
→ At $7/mo, we''re not trying to replace your agency — we''re making sure the work is actually getting done every single day.</p>
<p style="margin:0 0 1em 0"><strong>"I''m not technical."</strong><br>
→ Setup takes about 5 minutes. We walk you through it.</p>
<p style="margin:0 0 1em 0">If this sounds useful: <a href="https://grittie.io/start/">https://grittie.io/start/</a></p>
<p style="margin:0 0 0 0">— Brian<br>Grittie</p>',
  'Hey {{decision_maker_name}},

Just following up on my last note about {{company_name}}''s ad performance.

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
  4, 1, NOW(), NOW()
WHERE @existing = 0;

-- ── Step 4: Last chance ───────────────────────────────────────────────────────
INSERT INTO email_sequences
  (campaign_id, step_number, name, subject, body_html, body_text, delay_days, is_active, created_at, updated_at)
SELECT NULL, 4,
  'Step 4 — Last chance',
  'Last note — {{company_name}}',
  '<p style="margin:0 0 1em 0">Hi {{decision_maker_name}},</p>
<p style="margin:0 0 1em 0">I''ll keep this short — this is my last note.</p>
<p style="margin:0 0 1em 0">If your Google Ads for {{company_name}} are performing exactly how you want them to, that''s great. No need to reply.</p>
<p style="margin:0 0 1em 0">But if there''s any doubt — if you''ve ever looked at your ad spend and wondered where the calls went — Grittie is worth 5 minutes of your time.</p>
<p style="margin:0 0 1em 0">$7/month. AI-managed. No agency markup. Built for {{service_type}} businesses in {{location}} and everywhere else.</p>
<p style="margin:0 0 1em 0">→ <a href="https://grittie.io/start/">https://grittie.io/start/</a></p>
<p style="margin:0 0 0 0">Wishing you a full calendar,<br>Brian<br>Grittie | grittie.io</p>',
  'Hi {{decision_maker_name}},

I''ll keep this short — this is my last note.

If your Google Ads for {{company_name}} are performing exactly how you want them to, that''s great. No need to reply.

But if there''s any doubt — if you''ve ever looked at your ad spend and wondered where the calls went — Grittie is worth 5 minutes of your time.

$7/month. AI-managed. No agency markup. Built for {{service_type}} businesses in {{location}} and everywhere else.

→ https://grittie.io/start/

Wishing you a full calendar,
Brian
Grittie | grittie.io',
  5, 1, NOW(), NOW()
WHERE @existing = 0;

SELECT CONCAT(
  'Inserted: ', ROW_COUNT(), ' row(s). Total global steps: ',
  (SELECT COUNT(*) FROM email_sequences WHERE campaign_id IS NULL)
) AS result;
