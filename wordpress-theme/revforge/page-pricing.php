<?php
/**
 * Template Name: Pricing Page
 */

add_filter( 'revforge_faq_schema_items', function() {
    return [
        [
            'question' => 'What\'s included in the AI Only plan?',
            'answer'   => 'The AI Only plan gives you full access to Grittie\'s AI platform: Google Ads monitoring, the action queue, RSA copy generator, negative keyword engine, budget optimizer, and lead tracking dashboard.',
        ],
        [
            'question' => 'What does the AI + Human plan add?',
            'answer'   => 'AI + Human adds a dedicated Grittie account manager: monthly strategy calls, hands-on campaign setup, ad copy review, and direct Slack/text access.',
        ],
        [
            'question' => 'Do I need a Google Ads account to get started?',
            'answer'   => 'Yes — Grittie connects to your existing Google Ads account via secure OAuth. If you don\'t have one, Grittie walks you through setup.',
        ],
        [
            'question' => 'Is there a free trial?',
            'answer'   => 'Yes. 14-day free trial, no credit card required. We don\'t auto-charge, and your data is kept for 30 days if you decide not to continue.',
        ],
        [
            'question' => 'Can I upgrade from AI Only to AI + Human later?',
            'answer'   => 'Absolutely. Upgrade any time from your dashboard. Your account manager will reach out within one business day.',
        ],
    ];
} );

get_header(); ?>

<style>
/* ── Pricing toggle layout fix ─────────────────────────────── */
.pricing-toggle-section {
    background: var(--concrete);
    padding: 48px 0 0;
    text-align: center;
}
.pricing-save-note {
    font-size: .8125rem;
    color: var(--gravel);
    margin-top: 10px;
    min-height: 1.2em;
}

/* ── Annual price visibility ───────────────────────────────── */
.price-monthly { display: flex; align-items: baseline; gap: 2px; }
.price-annual  { display: none; align-items: baseline; gap: 2px; }
body.billing-annual .price-monthly { display: none; }
body.billing-annual .price-annual  { display: flex; }
body.billing-annual .pricing-save-note { color: var(--orange); font-weight: 600; }

/* ── Annual strikethrough on card ─────────────────────────── */
.plan-card__was {
    font-size: .8125rem;
    text-decoration: line-through;
    opacity: .45;
    margin-right: 4px;
    display: none;
}
body.billing-annual .plan-card__was { display: inline; }

/* ── Social proof row ─────────────────────────────────────── */
.pricing-social-proof {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 10px;
    margin: 28px 0 0;
    font-size: .875rem;
    color: var(--gravel);
}
.pricing-social-proof .avatars {
    display: flex;
}
.pricing-social-proof .avatars span {
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: var(--orange);
    border: 2px solid var(--concrete);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: .6rem;
    font-weight: 700;
    color: var(--charcoal);
    margin-left: -8px;
}
.pricing-social-proof .avatars span:first-child { margin-left: 0; }
.pricing-social-proof strong { color: var(--charcoal); }

/* ── Sticky CTA bar (mobile only) ─────────────────────────── */
.sticky-cta-bar {
    display: none;
    position: fixed;
    bottom: 0;
    left: 0;
    right: 0;
    z-index: 999;
    background: var(--charcoal);
    padding: 12px 16px calc(12px + env(safe-area-inset-bottom));
    box-shadow: 0 -4px 24px rgba(0,0,0,.18);
    gap: 10px;
    align-items: center;
    justify-content: center;
}
.sticky-cta-bar .sticky-label {
    font-size: .8125rem;
    color: rgba(255,255,255,.55);
    white-space: nowrap;
}
.sticky-cta-bar .btn-plan--primary {
    flex: 1;
    text-align: center;
    max-width: 260px;
    padding: 14px 20px;
}
@media (max-width: 640px) {
    .sticky-cta-bar { display: flex; }
    .pricing-plans { padding-bottom: 100px; }
}

/* ── Plan card price block tweak ─────────────────────────── */
.plan-card__price-block { margin-bottom: 4px; }
.plan-card__annual-note {
    font-size: .8125rem;
    margin-bottom: 20px;
    display: none;
}
.plan-card:not(.plan-card--featured) .plan-card__annual-note { color: var(--gravel); }
.plan-card--featured .plan-card__annual-note { color: rgba(255,255,255,.45); }
body.billing-annual .plan-card__annual-note { display: block; }
body.billing-annual .plan-card__tagline { margin-top: 0; }

/* ── compare-wrap overflow ───────────────────────────────── */
.compare-wrap {
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    margin: 0 -16px;
    padding: 0 16px;
}
@media (min-width: 640px) { .compare-wrap { margin: 0; padding: 0; } }
.compare-tr-divider td {
    background: rgba(255,255,255,.06);
    color: rgba(255,255,255,.45);
    font-size: .8125rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: .06em;
    padding: 10px 16px;
}
.compare-th--featured { color: var(--orange) !important; }
</style>

<main id="main">

    <!-- ░░ HERO ░░ -->
    <section class="pricing-hero">
        <div class="container pricing-hero__inner">
            <div class="pricing-hero__eyebrow">Simple pricing</div>
            <h1>Pick your level of&nbsp;support.</h1>
            <p>Start with AI automation at $7/mo.<br>Add a human expert when you&nbsp;need one.</p>
            <p class="pricing-hero__subtext">No setup fees. No contracts. Cancel anytime.</p>
        </div>
    </section>

    <!-- ░░ BILLING TOGGLE ░░ -->
    <section class="pricing-toggle-section">
        <div class="container">
            <div class="pricing-toggle-wrap" role="group" aria-label="Billing period">
                <button class="toggle-btn active" id="btn-monthly" aria-pressed="true" onclick="setBilling('monthly')">Monthly</button>
                <button class="toggle-btn" id="btn-annual" aria-pressed="false" onclick="setBilling('annual')">Annual <span class="save-badge" id="save-badge">Save 17%</span></button>
            </div>
            <p class="pricing-save-note" id="save-note">Pay month-to-month, cancel anytime.</p>
        </div>
    </section>

    <!-- ░░ PLAN CARDS ░░ -->
    <section class="pricing-plans">
        <div class="container">
            <div class="pricing-plans__grid">

                <!-- AI Only -->
                <article class="plan-card" aria-label="AI Only plan">
                    <div class="plan-card__tier">AI Only</div>
                    <div class="plan-card__price-block">
                        <div class="plan-card__price price-monthly" aria-live="polite">
                            <span class="plan-card__dollar">$</span>
                            <span class="plan-card__amount">7</span>
                            <span class="plan-card__period">/mo</span>
                        </div>
                        <div class="plan-card__price price-annual" aria-live="polite">
                            <span class="plan-card__dollar">$</span>
                            <span class="plan-card__amount">5</span>
                            <span class="plan-card__period">/mo</span>
                        </div>
                    </div>
                    <div class="plan-card__annual-note">Billed $58/yr &mdash; <span class="plan-card__was">$84</span> save $26</div>
                    <p class="plan-card__tagline">Full AI platform.<br>You stay in control.</p>
                    <ul class="plan-card__features">
                        <li><span class="check" aria-hidden="true">✓</span> Google Ads AI monitoring</li>
                        <li><span class="check" aria-hidden="true">✓</span> Weekly action queue</li>
                        <li><span class="check" aria-hidden="true">✓</span> RSA copy generator</li>
                        <li><span class="check" aria-hidden="true">✓</span> Negative keyword engine</li>
                        <li><span class="check" aria-hidden="true">✓</span> Smart budget optimizer</li>
                        <li><span class="check" aria-hidden="true">✓</span> Lead tracking dashboard</li>
                        <li><span class="check" aria-hidden="true">✓</span> Email support</li>
                    </ul>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register?plan=ai&billing=monthly' ); ?>"
                       class="btn-plan btn-plan--outline js-plan-link"
                       data-plan="ai">Start Free Trial</a>
                </article>

                <!-- AI + Human -->
                <article class="plan-card plan-card--featured" aria-label="AI plus Human plan, most popular">
                    <div class="plan-card__badge">Most Popular</div>
                    <div class="plan-card__tier">AI + Human</div>
                    <div class="plan-card__price-block">
                        <div class="plan-card__price price-monthly" aria-live="polite">
                            <span class="plan-card__dollar">$</span>
                            <span class="plan-card__amount">250</span>
                            <span class="plan-card__period">/mo</span>
                        </div>
                        <div class="plan-card__price price-annual" aria-live="polite">
                            <span class="plan-card__dollar">$</span>
                            <span class="plan-card__amount">208</span>
                            <span class="plan-card__period">/mo</span>
                        </div>
                    </div>
                    <div class="plan-card__annual-note">Billed $2,500/yr &mdash; <span class="plan-card__was">$3,000</span> save $500</div>
                    <p class="plan-card__tagline">AI does the work.<br>A real expert has your back.</p>
                    <ul class="plan-card__features">
                        <li><span class="check" aria-hidden="true">✓</span> Everything in AI Only</li>
                        <li class="plan-card__section-label">Plus hands-on management</li>
                        <li><span class="check" aria-hidden="true">✓</span> <strong>Dedicated account manager</strong></li>
                        <li><span class="check" aria-hidden="true">✓</span> Monthly strategy call (60 min)</li>
                        <li><span class="check" aria-hidden="true">✓</span> Hands-on campaign setup</li>
                        <li><span class="check" aria-hidden="true">✓</span> Ad copy review &amp; approval</li>
                        <li><span class="check" aria-hidden="true">✓</span> Direct Slack + text access</li>
                        <li><span class="check" aria-hidden="true">✓</span> Priority same-day support</li>
                    </ul>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register?plan=human&billing=monthly' ); ?>"
                       class="btn-plan btn-plan--primary js-plan-link"
                       data-plan="human">Get Started</a>
                </article>

            </div>

            <!-- SOCIAL PROOF -->
            <div class="pricing-social-proof">
                <div class="avatars" aria-hidden="true">
                    <span>JB</span><span>KL</span><span>TR</span><span>AM</span><span>+</span>
                </div>
                <span>Trusted by <strong>400+ contractors</strong> to grow their&nbsp;pipeline</span>
            </div>

            <!-- TRUST ROW -->
            <div class="pricing-trust">
                <span>14-day free trial</span>
                <span class="pricing-trust__dot" aria-hidden="true">&#9679;</span>
                <span>No credit card required</span>
                <span class="pricing-trust__dot" aria-hidden="true">&#9679;</span>
                <span>Cancel anytime</span>
            </div>
        </div>
    </section>

    <!-- ░░ COMPARISON TABLE ░░ -->
    <section class="pricing-compare">
        <div class="container">
            <h2>Everything side by side.</h2>
            <div class="compare-wrap">
                <table class="compare-table">
                    <thead>
                        <tr>
                            <th scope="col">Feature</th>
                            <th scope="col">AI Only<br><span class="compare-th-price">$7/mo</span></th>
                            <th scope="col" class="compare-th--featured">AI + Human<br><span class="compare-th-price">$250/mo</span></th>
                        </tr>
                    </thead>
                    <tbody>
                        <tr><td>AI campaign monitoring</td>       <td><span class="compare-check" aria-label="Included">✓</span></td><td><span class="compare-check" aria-label="Included">✓</span></td></tr>
                        <tr><td>Action queue</td>                 <td><span class="compare-check" aria-label="Included">✓</span></td><td><span class="compare-check" aria-label="Included">✓</span></td></tr>
                        <tr><td>RSA copy generator</td>           <td><span class="compare-check" aria-label="Included">✓</span></td><td><span class="compare-check" aria-label="Included">✓</span></td></tr>
                        <tr><td>Negative keyword engine</td>      <td><span class="compare-check" aria-label="Included">✓</span></td><td><span class="compare-check" aria-label="Included">✓</span></td></tr>
                        <tr><td>Budget optimizer</td>             <td><span class="compare-check" aria-label="Included">✓</span></td><td><span class="compare-check" aria-label="Included">✓</span></td></tr>
                        <tr><td>Lead tracking dashboard</td>      <td><span class="compare-check" aria-label="Included">✓</span></td><td><span class="compare-check" aria-label="Included">✓</span></td></tr>
                        <tr class="compare-tr-divider"><td colspan="3">Hands-on management</td></tr>
                        <tr><td>Dedicated account manager</td>    <td><span class="compare-dash" aria-label="Not included">—</span></td><td><span class="compare-check" aria-label="Included">✓</span></td></tr>
                        <tr><td>Monthly strategy call</td>        <td><span class="compare-dash" aria-label="Not included">—</span></td><td><span class="compare-check" aria-label="Included">✓</span></td></tr>
                        <tr><td>Campaign setup &amp; structure</td><td><span class="compare-dash" aria-label="Not included">—</span></td><td><span class="compare-check" aria-label="Included">✓</span></td></tr>
                        <tr><td>Ad copy review &amp; approval</td><td><span class="compare-dash" aria-label="Not included">—</span></td><td><span class="compare-check" aria-label="Included">✓</span></td></tr>
                        <tr><td>Slack + text access</td>          <td><span class="compare-dash" aria-label="Not included">—</span></td><td><span class="compare-check" aria-label="Included">✓</span></td></tr>
                    </tbody>
                </table>
            </div>
        </div>
    </section>

    <!-- ░░ FAQ ░░ -->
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

<!-- ░░ STICKY MOBILE CTA (shown on scroll past hero) ░░ -->
<div class="sticky-cta-bar" id="sticky-cta" aria-hidden="true">
    <span class="sticky-label">14-day free trial &mdash; no card needed</span>
    <a href="<?php echo esc_url( revforge_app_url() . 'register?plan=human&billing=monthly' ); ?>"
       class="btn-plan btn-plan--primary js-sticky-link"
       id="sticky-cta-link">Get Started Free</a>
</div>

<script>
(function() {
    var billing = 'monthly';
    var appBase = '<?php echo esc_js( revforge_app_url() ); ?>';

    function setBilling(mode) {
        billing = mode;
        document.body.classList.toggle('billing-annual', mode === 'annual');

        // toggle buttons
        document.getElementById('btn-monthly').classList.toggle('active', mode === 'monthly');
        document.getElementById('btn-annual').classList.toggle('active', mode === 'annual');
        document.getElementById('btn-monthly').setAttribute('aria-pressed', mode === 'monthly' ? 'true' : 'false');
        document.getElementById('btn-annual').setAttribute('aria-pressed', mode === 'annual' ? 'true' : 'false');

        // save badge
        var badge = document.getElementById('save-badge');
        badge.classList.toggle('visible', mode === 'annual');

        // save note
        var note = document.getElementById('save-note');
        note.textContent = mode === 'annual'
            ? 'You\'re saving 17% with annual billing.'
            : 'Pay month-to-month, cancel anytime.';

        // update all CTA hrefs
        document.querySelectorAll('.js-plan-link').forEach(function(el) {
            el.href = appBase + 'register?plan=' + el.dataset.plan + '&billing=' + mode;
        });

        // sticky CTA
        var sticky = document.getElementById('sticky-cta-link');
        if (sticky) {
            sticky.href = appBase + 'register?plan=human&billing=' + mode;
        }
    }

    // expose for onclick
    window.setBilling = setBilling;

    // show sticky bar after scrolling past hero
    var stickyBar = document.getElementById('sticky-cta');
    var hero = document.querySelector('.pricing-hero');
    if (stickyBar && hero && window.innerWidth <= 640) {
        var io = new IntersectionObserver(function(entries) {
            var heroGone = !entries[0].isIntersecting;
            stickyBar.style.display = heroGone ? 'flex' : 'none';
            stickyBar.setAttribute('aria-hidden', heroGone ? 'false' : 'true');
        }, { threshold: 0 });
        io.observe(hero);
    }
})();
</script>

<?php get_footer();
