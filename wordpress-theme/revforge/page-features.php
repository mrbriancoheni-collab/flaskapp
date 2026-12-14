<?php
/**
 * Template Name: Features Page
 */

// HowTo schema steps for JSON-LD (picked up by inc/seo.php)
add_filter( 'revforge_howto_schema_steps', function() {
    return [
        [
            'name' => 'Connect your Google Ads account',
            'text' => 'Sign up for Grittie and connect your Google Ads account via secure OAuth. Grittie imports your campaigns, ad groups, and keywords automatically.',
        ],
        [
            'name' => 'Review AI recommendations in the Action Queue',
            'text' => 'Grittie\'s AI analyzes your account and surfaces bid adjustments, negative keywords, and budget optimizations. Approve actions with one click.',
        ],
        [
            'name' => 'Generate high-quality ad copy with the RSA Generator',
            'text' => 'Enter your trade, city, and selling points. Grittie generates Google-compliant headlines and descriptions in seconds, with quality scoring tips.',
        ],
        [
            'name' => 'Block wasted spend with the Negative Keyword Engine',
            'text' => 'Grittie mines your search term reports, identifies wasteful queries, and adds negative keywords automatically — saving hundreds every month.',
        ],
        [
            'name' => 'Monitor leads and cost-per-lead',
            'text' => 'The Lead Tracking dashboard shows exactly which keywords, ads, and campaigns generate phone calls and form submissions, so you know your true cost per job booked.',
        ],
    ];
} );

get_header(); ?>

<main id="main">

    <!-- ░░ HERO ░░ -->
    <section class="features-hero">
        <div class="container">
            <div class="features-hero__eyebrow">Platform Features</div>
            <h1>Every tool a trade contractor needs to win on Google.</h1>
            <p class="features-hero__sub">Grittie combines AI automation, smart budgeting, and lead tracking into one platform built for the trades — not agencies.</p>
            <div class="features-hero__actions">
                <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="btn-orange">Start Free Trial &rarr;</a>
                <a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>" class="btn-ghost-white">See Pricing</a>
            </div>
        </div>
    </section>

    <!-- ░░ STATS STRIP ░░ -->
    <section class="stats-strip">
        <div class="container">
            <div class="stats-strip__grid">
                <div class="stats-strip__item">
                    <div class="stats-strip__num">1,200+</div>
                    <div class="stats-strip__label">Active contractors</div>
                </div>
                <div class="stats-strip__item">
                    <div class="stats-strip__num">$2.1M</div>
                    <div class="stats-strip__label">In wasted ad spend saved</div>
                </div>
                <div class="stats-strip__item">
                    <div class="stats-strip__num">84</div>
                    <div class="stats-strip__label">Avg. leads/mo per account</div>
                </div>
                <div class="stats-strip__item">
                    <div class="stats-strip__num">14-day</div>
                    <div class="stats-strip__label">Free trial, no credit card</div>
                </div>
            </div>
        </div>
    </section>

    <!-- ░░ FEATURE ROWS ░░ -->
    <section class="features-section">
        <div class="container">

            <!-- Row 1: AI Autopilot -->
            <div class="feature-row">
                <div class="feature-row__content">
                    <div class="feature-row__icon">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
                    </div>
                    <h2>Google Ads AI Autopilot</h2>
                    <p class="feature-row__body">Grittie monitors your campaigns 24/7 — adjusting bids, pausing underperformers, surfacing wasted spend before it compounds.</p>
                    <ul class="feature-row__list">
                        <li>Automatic bid adjustments by time, device, and location</li>
                        <li>Anomaly detection flags unusual spend within hours</li>
                        <li>Weekly action queue with one-click approvals</li>
                    </ul>
                </div>
                <div class="feature-row__visual">
                    <div class="feature-mock">
                        <div class="feature-mock__title">AI Action Queue</div>
                        <div class="mock-action-row mock-action-row--save">
                            ↓ Reduce bid on "emergency plumber" +12%
                            <span>Save $340/mo</span>
                        </div>
                        <div class="mock-action-row mock-action-row--pause">
                            ⏸ Pause underperforming ad group
                            <span>+8% CTR</span>
                        </div>
                        <div class="mock-action-row mock-action-row--add">
                            + Add 14 negative keywords
                            <span>Save $180/mo</span>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Row 2: RSA Copy Generator (flipped) -->
            <div class="feature-row feature-row--flip">
                <div class="feature-row__content">
                    <div class="feature-row__icon">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 013 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
                    </div>
                    <h2>Ad Copy That Actually Converts</h2>
                    <p class="feature-row__body">Stop staring at a blank ad form. Enter your trade and city — Grittie writes Google-compliant headlines and descriptions in seconds.</p>
                    <ul class="feature-row__list">
                        <li>Trade-specific language homeowners respond to</li>
                        <li>Enforces 30-char headline and 90-char description limits</li>
                        <li>Quality scoring shows exactly how to improve each ad</li>
                    </ul>
                </div>
                <div class="feature-row__visual">
                    <div class="feature-mock">
                        <div class="feature-mock__title">RSA Generator</div>
                        <div class="mock-hl-row">
                            Phoenix HVAC Experts
                            <span class="mock-char-count">19</span>
                        </div>
                        <div class="mock-hl-row">
                            Same-Day AC Repair
                            <span class="mock-char-count">18</span>
                        </div>
                        <div class="mock-hl-row">
                            Licensed &amp; Insured HVAC
                            <span class="mock-char-count">22</span>
                        </div>
                        <div class="mock-hl-row">
                            Free Diagnostic + Same Day Service
                            <span class="mock-char-count mock-char-count--over">34 ⚠</span>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Row 3: Negative Keyword Engine -->
            <div class="feature-row">
                <div class="feature-row__content">
                    <div class="feature-row__icon">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                    </div>
                    <h2>Stop Paying for Bad Clicks</h2>
                    <p class="feature-row__body">Every irrelevant search costs you money. Grittie mines your search term reports, identifies wasteful queries, and adds negatives automatically.</p>
                    <ul class="feature-row__list">
                        <li>Trade-specific negative libraries for 12 contractor types</li>
                        <li>Auto-detects DIY queries, competitor names, geographic mismatches</li>
                        <li>Monthly audit reports show exactly how much you saved</li>
                    </ul>
                </div>
                <div class="feature-row__visual">
                    <div class="feature-mock">
                        <div class="feature-mock__title">Negative Keywords — HVAC</div>
                        <div style="padding: 8px 0;">
                            <span class="mock-kw-pill">how to fix ac yourself</span>
                            <span class="mock-kw-pill">hvac school</span>
                            <span class="mock-kw-pill">free hvac certification</span>
                            <span class="mock-kw-pill">carrier hvac parts</span>
                            <span class="mock-kw-pill">hvac technician jobs</span>
                            <span class="mock-kw-pill">diy furnace repair</span>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Row 4: Budget Optimizer (flipped) -->
            <div class="feature-row feature-row--flip">
                <div class="feature-row__content">
                    <div class="feature-row__icon">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/></svg>
                    </div>
                    <h2>Spend Where It Works</h2>
                    <p class="feature-row__body">Stop guessing. Grittie analyzes every campaign and reallocates budget from underperformers to your best converters.</p>
                    <ul class="feature-row__list">
                        <li>Seasonal recommendations based on your trade's demand curves</li>
                        <li>Campaign ROI scoring shows where every dollar goes</li>
                        <li>One-click reallocation with approval-gated auto-execute</li>
                    </ul>
                </div>
                <div class="feature-row__visual">
                    <div class="feature-mock">
                        <div class="feature-mock__title">Budget Overview</div>
                        <div class="mock-bar-row">
                            <div class="mock-bar-item mock-bar-item--med" style="height:60%"></div>
                            <div class="mock-bar-item mock-bar-item--hi" style="height:90%"></div>
                            <div class="mock-bar-item" style="height:35%"></div>
                            <div class="mock-bar-item mock-bar-item--med" style="height:70%"></div>
                            <div class="mock-bar-item mock-bar-item--hi" style="height:85%"></div>
                        </div>
                        <div style="display:flex;justify-content:space-between;font-size:.75rem;color:rgba(255,255,255,.4);">
                            <span>AC Repair</span><span>Furnace</span><span>Tune-Up</span><span>Emergency</span><span>Install</span>
                        </div>
                    </div>
                </div>
            </div>

            <!-- Row 5: Lead Tracking -->
            <div class="feature-row">
                <div class="feature-row__content">
                    <div class="feature-row__icon">
                        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.81a19.79 19.79 0 01-3.07-8.67A2 2 0 012 .84h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.09 8.91a16 16 0 006 6l1.27-1.27a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 15.92v1z"/></svg>
                    </div>
                    <h2>Know Which Ads Book Jobs</h2>
                    <p class="feature-row__body">Close the loop between ad spend and booked jobs. See exactly which keyword triggered each call and form submission.</p>
                    <ul class="feature-row__list">
                        <li>Call tracking links each inbound call to the ad that drove it</li>
                        <li>Form attribution connects conversions to keywords</li>
                        <li>Cost-per-lead dashboard updated daily</li>
                    </ul>
                </div>
                <div class="feature-row__visual">
                    <div class="feature-mock">
                        <div class="feature-mock__title">This Month</div>
                        <div class="mock-stat-line">
                            <span class="mock-stat-line__label">Total Leads</span>
                            <span class="mock-stat-line__val">84</span>
                        </div>
                        <div class="mock-stat-line">
                            <span class="mock-stat-line__label">Cost Per Lead</span>
                            <span class="mock-stat-line__val">$31.20</span>
                        </div>
                        <div class="mock-stat-line">
                            <span class="mock-stat-line__label">Top Keyword</span>
                            <span class="mock-stat-line__val">ac repair phoenix</span>
                        </div>
                        <div class="mock-stat-line">
                            <span class="mock-stat-line__label">Call Conv. Rate</span>
                            <span class="mock-stat-line__val">18.4%</span>
                        </div>
                    </div>
                </div>
            </div>

        </div>
    </section>

    <?php get_template_part( 'template-parts/cta-band' ); ?>

</main>

<?php get_footer();
