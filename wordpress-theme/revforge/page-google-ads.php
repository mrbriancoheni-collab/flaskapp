<?php
/**
 * Template Name: Google Ads Agent
 * Product page for the Google Ads AI agent. Slug: google-ads
 */
get_header(); ?>

<main id="main">

    <!-- Hero -->
    <section class="product-hero">
        <div class="container">
            <div class="product-hero__inner">
                <div class="product-hero__eyebrow">Google Ads Agent</div>
                <h1>Your Google Ads on autopilot. 24/7.</h1>
                <p>The Google Ads Agent monitors your campaigns every hour, adjusts bids, writes new ad copy, blocks irrelevant searches, and reports what matters. You set the budget. AI handles the rest.</p>
                <div class="product-hero__actions">
                    <a href="<?php echo esc_url( revforge_app_url() . 'register?agent=google-ads' ); ?>" class="btn btn-primary btn-lg">Start Free Trial</a>
                    <a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>" class="btn btn-outline-white btn-lg">See Pricing</a>
                </div>
            </div>
        </div>
    </section>

    <!-- Stats -->
    <section class="product-stats">
        <div class="container">
            <div class="product-stats__grid">
                <div class="product-stat">
                    <span class="product-stat__val">$28</span>
                    <span class="product-stat__label">avg. cost per lead</span>
                </div>
                <div class="product-stat">
                    <span class="product-stat__val">2.4&times;</span>
                    <span class="product-stat__label">more leads in 90 days</span>
                </div>
                <div class="product-stat">
                    <span class="product-stat__val">24/7</span>
                    <span class="product-stat__label">campaign monitoring</span>
                </div>
            </div>
        </div>
    </section>

    <!-- How it works -->
    <section class="product-how">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">How it works</span>
                <h2>Live in under 10 minutes</h2>
                <p>No agency onboarding. No weeks of setup. The agent is running your campaigns the same day.</p>
            </div>
            <div class="how-steps">
                <div class="how-step">
                    <span class="how-step__num">01</span>
                    <div class="how-step__title">Connect your Google Ads account</div>
                    <p class="how-step__desc">Link your existing account or the agent creates one. Read-only access to audit, full access to optimize.</p>
                </div>
                <div class="how-step">
                    <span class="how-step__num">02</span>
                    <div class="how-step__title">Set your monthly budget and trade focus</div>
                    <p class="how-step__desc">Tell the agent your budget, your trade, and your service area. That's it. No keyword research required.</p>
                </div>
                <div class="how-step">
                    <span class="how-step__num">03</span>
                    <div class="how-step__title">AI takes over — optimize, test, report</div>
                    <p class="how-step__desc">The agent monitors every campaign hourly, runs A/B copy tests, blocks wasted spend, and sends you a weekly summary of what's working.</p>
                </div>
            </div>
        </div>
    </section>

    <!-- Features -->
    <section class="product-features">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">What the agent does</span>
                <h2>Everything Google Ads needs. Automated.</h2>
            </div>
            <div class="product-features-list">
                <div class="product-feature-item">
                    <div class="product-feature-item__icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M18 20V10M12 20V4M6 20v-6"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Bid Optimization</div>
                        <p class="product-feature-item__desc">Hourly bid adjustments based on conversion data, time-of-day, device, and location signals.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><circle cx="11" cy="11" r="8"/><path d="M21 21l-4.35-4.35"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Keyword Management</div>
                        <p class="product-feature-item__desc">Discovers new high-intent keywords, pauses underperformers, and expands into profitable search terms automatically.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon" style="background:var(--violet);color:var(--lime)">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Negative Keyword Automation</div>
                        <p class="product-feature-item__desc">Blocks irrelevant searches before they waste budget — updated daily from your search term data.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon" style="background:var(--violet);color:var(--lime)">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 013 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Ad Copy Generation</div>
                        <p class="product-feature-item__desc">Writes and tests responsive search ads tailored to your trade, service area, and seasonal demand.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Budget Allocation</div>
                        <p class="product-feature-item__desc">Shifts spend toward campaigns and ad groups generating real calls and form submissions.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.81 19.79 19.79 0 01.92 1.18 2 2 0 012.9.01h3a2 2 0 012 1.72 12.84 12.84 0 00.7 2.81 2 2 0 01-.45 2.11L7.09 7.91a16 16 0 006 6l1.27-1.27a2 2 0 012.11-.45 12.84 12.84 0 002.81.7A2 2 0 0122 14.92z"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Call &amp; Lead Tracking</div>
                        <p class="product-feature-item__desc">Ties every phone call and form submit back to the keyword and ad that caused it. Know your real CPL.</p>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- CTA -->
    <section class="product-cta">
        <div class="container">
            <h2>Start your free trial today</h2>
            <p>14 days free. No credit card. The agent starts optimizing your campaigns within hours.</p>
            <a href="<?php echo esc_url( revforge_app_url() . 'register?agent=google-ads' ); ?>" class="btn btn-primary btn-lg">Start Free &mdash; No Credit Card</a>
        </div>
    </section>

</main>

<?php get_footer();
