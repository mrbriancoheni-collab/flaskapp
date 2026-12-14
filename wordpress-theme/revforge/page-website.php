<?php
/**
 * Template Name: Website Agent
 * Product page for the Website AI agent. Slug: website
 */
get_header(); ?>

<main id="main">

    <!-- Hero -->
    <section class="product-hero">
        <div class="container">
            <div class="product-hero__inner">
                <div class="product-hero__eyebrow">Website Agent</div>
                <h1>A website that works as hard as you do.</h1>
                <p>The Website Agent builds a fast, mobile-first, SEO-optimized website for your trade business. It automatically creates local service area pages, keeps content fresh, and converts more visitors into calls.</p>
                <div class="product-hero__actions">
                    <a href="<?php echo esc_url( revforge_app_url() . 'register?agent=website' ); ?>" class="btn btn-primary btn-lg">Start Free Trial</a>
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
                    <span class="product-stat__val">#1</span>
                    <span class="product-stat__label">local SEO from day one</span>
                </div>
                <div class="product-stat">
                    <span class="product-stat__val">&lt;2s</span>
                    <span class="product-stat__label">page load time</span>
                </div>
                <div class="product-stat">
                    <span class="product-stat__val">48 hrs</span>
                    <span class="product-stat__label">from signup to live site</span>
                </div>
            </div>
        </div>
    </section>

    <!-- How it works -->
    <section class="product-how">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">How it works</span>
                <h2>Your site, built in 48 hours</h2>
                <p>Answer a few questions. The agent builds the rest — pages, copy, local SEO, and all.</p>
            </div>
            <div class="how-steps">
                <div class="how-step">
                    <span class="how-step__num">01</span>
                    <div class="how-step__title">Answer 10 questions about your business</div>
                    <p class="how-step__desc">Your trade, service area, top services, and what makes you different. That's all the agent needs to get started.</p>
                </div>
                <div class="how-step">
                    <span class="how-step__num">02</span>
                    <div class="how-step__title">AI generates your full site with SEO copy</div>
                    <p class="how-step__desc">Service pages, city landing pages, an About page, and a contact form — all written to rank in local search.</p>
                </div>
                <div class="how-step">
                    <span class="how-step__num">03</span>
                    <div class="how-step__title">Launch, then let the agent keep it optimized</div>
                    <p class="how-step__desc">The agent monitors rankings, refreshes content seasonally, and adds new local pages as your business expands.</p>
                </div>
            </div>
        </div>
    </section>

    <!-- Features -->
    <section class="product-features">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">What the agent does</span>
                <h2>Everything a trade contractor's website needs.</h2>
            </div>
            <div class="product-features-list">
                <div class="product-feature-item">
                    <div class="product-feature-item__icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Instant Site Generation</div>
                        <p class="product-feature-item__desc">Full website live in 48 hours — no designer, no developer, no endless revisions.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2a15.3 15.3 0 014 10 15.3 15.3 0 01-4 10 15.3 15.3 0 01-4-10 15.3 15.3 0 014-10z"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Local SEO Pages by City &amp; Trade</div>
                        <p class="product-feature-item__desc">Automatically generates "[Trade] in [City]" pages for every area you serve — the backbone of local search rankings.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon" style="background:var(--violet);color:var(--lime)">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><rect x="5" y="2" width="14" height="20" rx="2"/><path d="M12 18h.01"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Mobile-First Design</div>
                        <p class="product-feature-item__desc">Over 70% of trade searches happen on mobile. Your site loads fast and converts on every screen size.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon" style="background:var(--violet);color:var(--lime)">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><rect x="3" y="4" width="18" height="18" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Booking Integration</div>
                        <p class="product-feature-item__desc">One-click booking forms and click-to-call buttons on every page — built to convert at every stage.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Review Schema Markup</div>
                        <p class="product-feature-item__desc">Structured data that surfaces your star ratings directly in Google search results — more clicks, more calls.</p>
                    </div>
                </div>
                <div class="product-feature-item">
                    <div class="product-feature-item__icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22 6 12 13 2 6"/></svg>
                    </div>
                    <div>
                        <div class="product-feature-item__title">Auto-Updating Content</div>
                        <p class="product-feature-item__desc">The agent refreshes seasonal content, updates service area pages, and keeps your site ranking as your market evolves.</p>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- CTA -->
    <section class="product-cta">
        <div class="container">
            <h2>Get your website live in 48 hours</h2>
            <p>No developer. No designer. No delays. Start free and launch in two days.</p>
            <a href="<?php echo esc_url( revforge_app_url() . 'register?agent=website' ); ?>" class="btn btn-primary btn-lg">Start Free &mdash; No Credit Card</a>
        </div>
    </section>

</main>

<?php get_footer();
