<?php
/**
 * Template Name: Free Tools Page
 * Redesigned: product-card layout with lime FREE badges and orange square icons.
 */
get_header(); ?>

<main id="main">

    <!-- HERO -->
    <section class="inner-hero">
        <div class="container">
            <span class="inner-hero__eyebrow">Free Tools</span>
            <h1>Tools that do the work, not just the&nbsp;math.</h1>
            <p>Free, no-login utilities built specifically for trade contractors running Google Ads. No account required.</p>
        </div>
    </section>

    <!-- TOOLS GRID: product cards -->
    <section class="tools-section">
        <div class="container">
            <div class="tools-product-grid">

                <div class="tool-product-card">
                    <div class="tool-product-card__top">
                        <div class="tool-product-card__icon" aria-hidden="true">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 013 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
                        </div>
                        <span class="tool-product-card__badge">FREE</span>
                    </div>
                    <h3>RSA Headline Generator</h3>
                    <p>Enter your trade and city. Get 15 Google-compliant headlines with character counts and quality scores — in under 10 seconds.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'tools/rsa' ); ?>" class="btn-orange btn-orange--block">Generate Headlines &rarr;</a>
                </div>

                <div class="tool-product-card">
                    <div class="tool-product-card__top">
                        <div class="tool-product-card__icon" aria-hidden="true">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                        </div>
                        <span class="tool-product-card__badge">FREE</span>
                    </div>
                    <h3>Negative Keyword Builder</h3>
                    <p>Select your trade. Download a ready-to-import CSV of 300–600 negative keywords that blocks DIY queries, job seekers, and geographic mismatches.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'tools/negatives' ); ?>" class="btn-orange btn-orange--block">Build Negative List &rarr;</a>
                </div>

                <div class="tool-product-card">
                    <div class="tool-product-card__top">
                        <div class="tool-product-card__icon" aria-hidden="true">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/></svg>
                        </div>
                        <span class="tool-product-card__badge">FREE</span>
                    </div>
                    <h3>Budget Calculator</h3>
                    <p>Enter your trade, market size, and target cost-per-lead. Get a recommended daily budget with breakdown by campaign type — no signup needed.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'tools/budget' ); ?>" class="btn-orange btn-orange--block">Calculate Budget &rarr;</a>
                </div>

                <div class="tool-product-card">
                    <div class="tool-product-card__top">
                        <div class="tool-product-card__icon" aria-hidden="true">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.81a19.79 19.79 0 01-3.07-8.67A2 2 0 012 .84h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.09 8.91a16 16 0 006 6l1.27-1.27a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 15.92v1z"/></svg>
                        </div>
                        <span class="tool-product-card__badge">FREE</span>
                    </div>
                    <h3>Cost Per Lead Calculator</h3>
                    <p>Know your true cost-per-lead and cost-per-booked-job, not just cost-per-click. See where your budget is profitable and where it's not.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'tools/cpl' ); ?>" class="btn-orange btn-orange--block">Calculate CPL &rarr;</a>
                </div>

                <div class="tool-product-card">
                    <div class="tool-product-card__top">
                        <div class="tool-product-card__icon" aria-hidden="true">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M18 20V10"/><path d="M12 20V4"/><path d="M6 20v-6"/></svg>
                        </div>
                        <span class="tool-product-card__badge">FREE</span>
                    </div>
                    <h3>Ad Spend ROI Estimator</h3>
                    <p>Enter your average ticket and close rate. See the minimum cost-per-lead that makes Google Ads profitable — before you spend a dollar.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'tools/roi' ); ?>" class="btn-orange btn-orange--block">Estimate ROI &rarr;</a>
                </div>

                <div class="tool-product-card">
                    <div class="tool-product-card__top">
                        <div class="tool-product-card__icon" aria-hidden="true">
                            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
                        </div>
                        <span class="tool-product-card__badge">FREE</span>
                    </div>
                    <h3>Keyword Research Tool</h3>
                    <p>Enter a trade and zip code. Get a list of high-intent local keywords with estimated search volume and competition level — no Google account needed.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'tools/keywords' ); ?>" class="btn-orange btn-orange--block">Research Keywords &rarr;</a>
                </div>

            </div>
        </div>
    </section>

    <!-- UPGRADE CTA -->
    <section class="tools-upgrade">
        <div class="container">
            <div class="tools-upgrade__inner">
                <span class="page-eyebrow">Want this automated?</span>
                <h2>These tools come built into Grittie.</h2>
                <p>Start with the full AI platform for $7/mo. Connect your Google Ads account and Grittie runs these automatically — every week, without you lifting a finger.</p>
                <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="btn-orange">Start 14-Day Free Trial &rarr;</a>
            </div>
        </div>
    </section>

    <?php get_template_part( 'template-parts/cta-band' ); ?>

</main>

<?php get_footer();
