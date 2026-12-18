<?php
/**
 * Template Name: Ad Guides Page
 */
get_header(); ?>

<main id="main">

    <!-- HERO -->
    <section class="inner-hero">
        <div class="container">
            <span class="inner-hero__eyebrow">Ad Guides</span>
            <h1>Everything you need to run Google Ads like a&nbsp;pro.</h1>
            <p>Practical guides built for trade contractors — not agencies. No fluff, no filler. Just what works.</p>
        </div>
    </section>

    <!-- FEATURED GUIDE -->
    <section class="guides-featured">
        <div class="container">
            <article class="guide-featured-card">
                <div class="guide-featured-card__rivet">Getting Started</div>
                <div class="guide-featured-card__content">
                    <h2>How to Set Up Google Ads for Trade Contractors: The Complete Guide</h2>
                    <p>Campaign structure, keyword match types, bid strategy, negative keywords, and landing page basics — everything you need before you spend your first dollar. Used by 1,200+ contractors.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="btn-orange">Read the Full Guide &rarr;</a>
                </div>
                <div class="guide-featured-card__tag">
                    <span>Most read</span>
                </div>
            </article>
        </div>
    </section>

    <!-- GUIDES GRID -->
    <section class="guides-section">
        <div class="container">
            <div class="guides-grid">

                <article class="guide-card">
                    <div class="guide-card__rivet">Keywords</div>
                    <h3>The 50 Negative Keywords Every Plumber Needs</h3>
                    <p>Block DIY queries, job seekers, and geographic mismatches that drain your budget with zero return.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </article>

                <article class="guide-card">
                    <div class="guide-card__rivet">Ad Copy</div>
                    <h3>Writing Headlines That Get Clicks in the Trades</h3>
                    <p>The exact formulas our AI uses to generate high-performing headlines for HVAC, electrical, roofing, and plumbing ads.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </article>

                <article class="guide-card">
                    <div class="guide-card__rivet">Budgeting</div>
                    <h3>How Much Should You Spend on Google Ads? (By Trade)</h3>
                    <p>Benchmark data for HVAC, plumbing, roofing, and electrical. Includes cost-per-click and cost-per-lead averages by region.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </article>

                <article class="guide-card">
                    <div class="guide-card__rivet">Tracking</div>
                    <h3>Setting Up Call Tracking for Google Ads</h3>
                    <p>Know exactly which keywords drive phone calls — and which ones cost you money without booking a single job.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </article>

                <article class="guide-card">
                    <div class="guide-card__rivet">Seasonality</div>
                    <h3>Seasonal Google Ads Strategy for HVAC Contractors</h3>
                    <p>Ramp up in spring/fall shoulder seasons and protect your budget during slow months. Month-by-month bid multiplier recommendations.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </article>

                <article class="guide-card">
                    <div class="guide-card__rivet">Landing Pages</div>
                    <h3>What Makes a Contractor Landing Page Convert</h3>
                    <p>The 7 elements every high-converting trade contractor landing page must have — with real-world before/after examples.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </article>

                <article class="guide-card">
                    <div class="guide-card__rivet">Competition</div>
                    <h3>How to Beat Local Competitors on Google Ads</h3>
                    <p>Outbid, out-write, and out-target the other companies in your market — without spending more money than they do.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </article>

                <article class="guide-card">
                    <div class="guide-card__rivet">Troubleshooting</div>
                    <h3>Why Your Google Ads Aren't Getting Calls</h3>
                    <p>A diagnostic checklist for contractors: poor quality score, wrong match types, bad landing pages, and 8 other common causes.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </article>

            </div>
        </div>
    </section>

    <!-- NEWSLETTER — violet CTA band -->
    <section class="guides-newsletter">
        <div class="container">
            <div class="guides-newsletter__inner">
                <div class="guides-newsletter__text">
                    <span class="page-eyebrow page-eyebrow--light">New guide every two weeks</span>
                    <h2>Trade tactics. Straight to your inbox.</h2>
                    <p>Join 3,400 contractors who get trade-specific Google Ads tactics in their inbox. No spam. Unsubscribe anytime.</p>
                </div>
                <form class="guides-newsletter__form" action="<?php echo esc_url( home_url( '/' ) ); ?>" method="post">
                    <div class="guides-newsletter__fields">
                        <input type="email" name="email" placeholder="Your work email" required class="guides-newsletter__input">
                        <button type="submit" class="btn-lime">Subscribe Free</button>
                    </div>
                    <p class="guides-newsletter__fine">No spam. One email every two weeks. Unsubscribe anytime.</p>
                </form>
            </div>
        </div>
    </section>

    <?php get_template_part( 'template-parts/cta-band' ); ?>

</main>

<?php get_footer();
