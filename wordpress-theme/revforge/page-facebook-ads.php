<?php
/**
 * Template Name: Facebook Ads Agent
 * Product page for the Facebook & Instagram AI agent. Slug: facebook-ads
 */
get_header(); ?>

<main id="main">

    <!-- Hero -->
    <section class="product-hero">
        <div class="container">
            <div class="product-hero__inner">
                <div class="product-hero__eyebrow">Facebook &amp; Instagram Agent</div>
                <h1>Find homeowners before they even search.</h1>
                <p>Most trade customers start on Facebook and Instagram. The Facebook Ads Agent targets high-intent homeowners in your service area, designs the creative, runs the campaigns, and optimizes toward booked jobs.</p>
                <div class="product-hero__actions">
                    <a href="<?php echo esc_url( revforge_app_url() . 'register?agent=facebook-ads' ); ?>" class="btn btn-primary btn-lg">Start Free Trial</a>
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
                    <span class="product-stat__val">12&times;</span>
                    <span class="product-stat__label">audience reach vs. search alone</span>
                </div>
                <div class="product-stat">
                    <span class="product-stat__val">30%</span>
                    <span class="product-stat__label">lower cost per lead vs. industry avg</span>
                </div>
                <div class="product-stat">
                    <span class="product-stat__val">24 hrs</span>
                    <span class="product-stat__label">audiences built and live</span>
                </div>
            </div>
        </div>
    </section>

    <!-- How it works -->
    <section class="product-how">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">How it works</span>
                <h2>Your social ads, fully managed</h2>
                <p>No graphic design. No audience research. No campaign manager. The agent handles it all.</p>
            </div>
            <div class="how-steps">
                <div class="how-step">
                    <span class="how-step__num">01</span>
                    <div class="how-step__title">Connect your Meta Business account</div>
                    <p class="how-step__desc">Link your Facebook and Instagram pages. The agent audits your existing ads and builds a performance baseline.</p>
                </div>
                <div class="how-step">
                    <span class="how-step__num">02</span>
                    <div class="how-step__title">Define your service area and ideal customer</div>
                    <p class="how-step__desc">Set your ZIP codes, your trade, and the jobs you want most. The agent builds the targeting from there.</p>
                </div>
                <div class="how-step">
                    <span class="how-step__num">03</span>
                    <div class="how-step__title">AI creates ads, builds audiences, and launches</div>
                    <p class="how-step__desc">The agent writes copy, generates creative concepts, sets up retargeting, and continuously tests what drives the best leads.</p>
                </div>
            </div>
        </div>
    </section>

    <!-- Features -->
    <section class="product-features">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">What the agent does</span>
                <h2>Social ads built for trade contractors.</h2>
            </div>
            <div class="product-features-list">
                <div class="product-feature-item">
                    <div class="product-feature-item__icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><circle cx="12" cy="8" r="4"/><path d="M6 20v-1a6 6 0 0112 0v1"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Lookalike Audience Building</div>
                        <p class="product-feature-item__desc">Builds audiences that mirror your best past customers — homeowners most likely to need your trade in your area.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M14 2H6a2 2 0 00-2 2v16a2 2 0 002 2h12a2 2 0 002-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Lead Form Campaigns</div>
                        <p class="product-feature-item__desc">Instant-load forms inside Facebook and Instagram capture leads without sending anyone to a website.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon" style="background:var(--violet);color:var(--lime)">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Retargeting Website Visitors</div>
                        <p class="product-feature-item__desc">Re-engages anyone who visited your site but didn't book — keeping your business top of mind until they're ready.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon" style="background:var(--violet);color:var(--lime)">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 9h6M9 15h6"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">AI Creative Generation</div>
                        <p class="product-feature-item__desc">Writes ad copy and generates creative briefs optimized for each placement — Feed, Stories, Reels.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Budget Optimization</div>
                        <p class="product-feature-item__desc">Automatically reallocates spend from underperforming ad sets to the audiences and creatives generating the most leads.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Conversion Tracking</div>
                        <p class="product-feature-item__desc">Tracks calls, form fills, and booked jobs back to the ad, audience, and creative that drove them.</p>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- CTA -->
    <section class="product-cta">
        <div class="container">
            <h2>Start reaching homeowners today</h2>
            <p>14 days free. No credit card. Your first campaigns go live within 24 hours.</p>
            <a href="<?php echo esc_url( revforge_app_url() . 'register?agent=facebook-ads' ); ?>" class="btn btn-primary btn-lg">Start Free &mdash; No Credit Card</a>
        </div>
    </section>

</main>

<?php get_footer();
