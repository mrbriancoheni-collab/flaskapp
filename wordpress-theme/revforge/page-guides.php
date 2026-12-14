<?php
/**
 * Template Name: Ad Guides Page
 */
get_header(); ?>

<main id="main">

    <!-- HERO -->
    <section class="inner-hero">
        <div class="container">
            <div class="inner-hero__eyebrow">Ad Guides</div>
            <h1>Everything you need to run Google Ads like a pro.</h1>
            <p>Practical guides built for trade contractors — not agencies. No fluff, no filler. Just what works.</p>
        </div>
    </section>

    <!-- GUIDES GRID -->
    <section class="guides-section">
        <div class="container">
            <div class="guides-grid">

                <div class="guide-card">
                    <div class="guide-card__tag">Getting Started</div>
                    <h3>How to Set Up Google Ads for HVAC Companies</h3>
                    <p>Campaign structure, keyword match types, and bid strategy — everything you need before you spend your first dollar.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </div>

                <div class="guide-card">
                    <div class="guide-card__tag">Keywords</div>
                    <h3>The 50 Negative Keywords Every Plumber Needs</h3>
                    <p>Block DIY queries, job seekers, and geographic mismatches that drain your budget with zero return.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </div>

                <div class="guide-card">
                    <div class="guide-card__tag">Ad Copy</div>
                    <h3>Writing Headlines That Get Clicks in the Trades</h3>
                    <p>The exact formulas our AI uses to generate high-performing headlines for HVAC, electrical, roofing, and plumbing ads.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </div>

                <div class="guide-card">
                    <div class="guide-card__tag">Budgeting</div>
                    <h3>How Much Should You Spend on Google Ads? (By Trade)</h3>
                    <p>Benchmark data for HVAC, plumbing, roofing, and electrical contractors. Includes cost-per-click and cost-per-lead averages by region.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </div>

                <div class="guide-card">
                    <div class="guide-card__tag">Tracking</div>
                    <h3>Setting Up Call Tracking for Google Ads</h3>
                    <p>Know exactly which keywords drive phone calls — and which ones cost you money without booking a single job.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </div>

                <div class="guide-card">
                    <div class="guide-card__tag">Seasonality</div>
                    <h3>Seasonal Google Ads Strategy for HVAC Contractors</h3>
                    <p>How to ramp up in spring/fall shoulder seasons and protect your budget during slow months. Includes month-by-month bid multiplier recommendations.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </div>

                <div class="guide-card">
                    <div class="guide-card__tag">Landing Pages</div>
                    <h3>What Makes a Contractor Landing Page Convert</h3>
                    <p>The 7 elements every high-converting trade contractor landing page must have — with real-world before/after examples.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </div>

                <div class="guide-card">
                    <div class="guide-card__tag">Competition</div>
                    <h3>How to Beat Local Competitors on Google Ads</h3>
                    <p>Outbid, out-write, and out-target the other companies in your market — without spending more money than they do.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </div>

                <div class="guide-card">
                    <div class="guide-card__tag">Troubleshooting</div>
                    <h3>Why Your Google Ads Aren't Getting Calls</h3>
                    <p>A diagnostic checklist for contractors: poor quality score, wrong match types, bad landing pages, and 8 other common causes.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="guide-card__link">Read guide &rarr;</a>
                </div>

            </div>
        </div>
    </section>

    <?php get_template_part( 'template-parts/cta-band' ); ?>

</main>

<?php get_footer();
