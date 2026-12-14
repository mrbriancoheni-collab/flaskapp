<?php
/**
 * Template Name: Pricing Page
 */

add_filter( 'revforge_faq_schema_items', function() {
    return [
        [
            'question' => 'What\'s included in the AI Only plan?',
            'answer'   => 'The AI Only plan gives you full access to Grittie\'s AI platform: Google Ads monitoring, the action queue, RSA copy generator, negative keyword engine, budget optimizer, and lead tracking dashboard. Everything runs automatically — you review and approve recommendations.',
        ],
        [
            'question' => 'What does the AI + Human plan add?',
            'answer'   => 'AI + Human adds a dedicated Grittie account manager who actively manages your Google Ads campaigns alongside the AI. This includes monthly strategy calls, hands-on campaign setup, ad creative review, and direct Slack/text access to your manager.',
        ],
        [
            'question' => 'Do I need a Google Ads account to get started?',
            'answer'   => 'Yes — Grittie connects to your existing Google Ads account via secure OAuth. If you don\'t have one, you can create a free Google Ads account at ads.google.com and connect it during onboarding.',
        ],
        [
            'question' => 'Is there a free trial?',
            'answer'   => 'Yes. Start with a 14-day free trial — no credit card required. After 14 days you\'ll choose a plan. We don\'t auto-charge, and your data is kept for 30 days if you decide not to continue.',
        ],
        [
            'question' => 'Can I upgrade from AI Only to AI + Human later?',
            'answer'   => 'Absolutely. Upgrade at any time from your account dashboard. Your account manager will reach out within one business day to schedule your onboarding call.',
        ],
    ];
} );

get_header(); ?>

<main id="main">

    <!-- HERO -->
    <section class="pricing-hero">
        <div class="container pricing-hero__inner">
            <div class="pricing-hero__eyebrow">Simple pricing</div>
            <h1>Pick your level of support.</h1>
            <p>Start with AI automation at $7/mo. Add a human expert for $250/mo.<br>No setup fees, no contracts. Cancel anytime.</p>
            <p class="pricing-hero__trial">14-day free trial &mdash; no credit card required.</p>
        </div>
    </section>

    <!-- PLAN CARDS -->
    <section class="pricing-plans">
        <div class="container">
            <div class="pricing-plans__grid">

                <!-- AI Only -->
                <div class="plan-card">
                    <div class="plan-card__label">AI Only</div>
                    <div class="plan-card__price">
                        <span class="plan-card__dollar">$</span>
                        <span class="plan-card__amount">7</span>
                        <span class="plan-card__period">/mo</span>
                    </div>
                    <p class="plan-card__tagline">Full AI platform. You stay in control.</p>
                    <ul class="plan-card__features">
                        <li><span class="check">✓</span> Google Ads AI monitoring</li>
                        <li><span class="check">✓</span> Weekly action queue with 1-click approvals</li>
                        <li><span class="check">✓</span> RSA copy generator</li>
                        <li><span class="check">✓</span> Negative keyword engine</li>
                        <li><span class="check">✓</span> Smart budget optimizer</li>
                        <li><span class="check">✓</span> Lead tracking dashboard</li>
                        <li><span class="check">✓</span> Email support</li>
                    </ul>
                    <a href="<?php echo revforge_app_url(); ?>register?plan=ai" class="btn-plan btn-plan--outline">Start Free Trial</a>
                </div>

                <!-- AI + Human -->
                <div class="plan-card plan-card--featured">
                    <div class="plan-card__badge">Most Popular</div>
                    <div class="plan-card__label">AI + Human</div>
                    <div class="plan-card__price">
                        <span class="plan-card__dollar">$</span>
                        <span class="plan-card__amount">250</span>
                        <span class="plan-card__period">/mo</span>
                    </div>
                    <p class="plan-card__tagline">AI does the work. A real expert has your back.</p>
                    <ul class="plan-card__features">
                        <li><span class="check">✓</span> Everything in AI Only</li>
                        <div class="plan-card__divider">Plus hands-on management</div>
                        <li><span class="check">✓</span> <strong>Dedicated account manager</strong></li>
                        <li><span class="check">✓</span> Monthly strategy call (60 min)</li>
                        <li><span class="check">✓</span> Hands-on campaign setup &amp; structure</li>
                        <li><span class="check">✓</span> Ad copy review and approval</li>
                        <li><span class="check">✓</span> Direct Slack + text access</li>
                        <li><span class="check">✓</span> Priority support (same-day response)</li>
                    </ul>
                    <a href="<?php echo revforge_app_url(); ?>register?plan=human" class="btn-plan btn-plan--primary">Get Started</a>
                </div>

            </div>
        </div>
    </section>

    <!-- COMPARISON TABLE -->
    <section class="pricing-compare">
        <div class="container">
            <h2>Everything side by side.</h2>
            <div style="overflow-x:auto;">
                <table class="compare-table">
                    <thead>
                        <tr>
                            <th>Feature</th>
                            <th>AI Only<br><span style="font-size:.75rem;font-weight:400;opacity:.7;">$7/mo</span></th>
                            <th>AI + Human<br><span style="font-size:.75rem;font-weight:400;opacity:.7;">$250/mo</span></th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr><td>AI campaign monitoring</td><td><span class="compare-check">✓</span></td><td><span class="compare-check">✓</span></td></tr>
                        <tr><td>Action queue</td><td><span class="compare-check">✓</span></td><td><span class="compare-check">✓</span></td></tr>
                        <tr><td>RSA copy generator</td><td><span class="compare-check">✓</span></td><td><span class="compare-check">✓</span></td></tr>
                        <tr><td>Negative keyword engine</td><td><span class="compare-check">✓</span></td><td><span class="compare-check">✓</span></td></tr>
                        <tr><td>Budget optimizer</td><td><span class="compare-check">✓</span></td><td><span class="compare-check">✓</span></td></tr>
                        <tr><td>Lead tracking dashboard</td><td><span class="compare-check">✓</span></td><td><span class="compare-check">✓</span></td></tr>
                        <tr><td>Dedicated account manager</td><td><span class="compare-dash">—</span></td><td><span class="compare-check">✓</span></td></tr>
                        <tr><td>Monthly strategy call</td><td><span class="compare-dash">—</span></td><td><span class="compare-check">✓</span></td></tr>
                        <tr><td>Campaign setup &amp; structure</td><td><span class="compare-dash">—</span></td><td><span class="compare-check">✓</span></td></tr>
                        <tr><td>Ad copy review &amp; approval</td><td><span class="compare-dash">—</span></td><td><span class="compare-check">✓</span></td></tr>
                        <tr><td>Slack + text access</td><td><span class="compare-dash">—</span></td><td><span class="compare-check">✓</span></td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    </section>

    <!-- FAQ -->
    <section class="pricing-faq">
        <div class="container pricing-faq__inner">
            <h2>Frequently asked questions</h2>
            <div class="faq-list">

                <details class="faq-item">
                    <summary class="faq-question">What's included in the AI Only plan?</summary>
                    <div class="faq-answer">
                        <p>The AI Only plan gives you full access to Grittie's AI platform: Google Ads monitoring, the action queue, RSA copy generator, negative keyword engine, budget optimizer, and lead tracking dashboard. Everything runs automatically — you review and approve recommendations.</p>
                    </div>
                </details>

                <details class="faq-item">
                    <summary class="faq-question">What does the AI + Human plan add?</summary>
                    <div class="faq-answer">
                        <p>AI + Human adds a dedicated Grittie account manager who actively manages your Google Ads campaigns alongside the AI. This includes monthly strategy calls, hands-on campaign setup, ad creative review, and direct Slack/text access to your manager.</p>
                    </div>
                </details>

                <details class="faq-item">
                    <summary class="faq-question">Do I need a Google Ads account to get started?</summary>
                    <div class="faq-answer">
                        <p>Yes — Grittie connects to your existing Google Ads account via secure OAuth. If you don't have one yet, you can create a free Google Ads account at ads.google.com and connect it during onboarding. Grittie guides you through the whole setup.</p>
                    </div>
                </details>

                <details class="faq-item">
                    <summary class="faq-question">Is there a free trial?</summary>
                    <div class="faq-answer">
                        <p>Yes. Start with a 14-day free trial — no credit card required. After 14 days you'll be prompted to choose a plan. We won't charge you automatically, and your data is kept for 30 days if you decide not to continue.</p>
                    </div>
                </details>

                <details class="faq-item">
                    <summary class="faq-question">Can I upgrade from AI Only to AI + Human later?</summary>
                    <div class="faq-answer">
                        <p>Absolutely. Upgrade at any time from your account dashboard. Your dedicated account manager will reach out within one business day to schedule your onboarding call and get your campaigns dialed in.</p>
                    </div>
                </details>

            </div>
        </div>
    </section>

    <?php get_template_part( 'template-parts/cta-band' ); ?>

</main>

<?php get_footer();
