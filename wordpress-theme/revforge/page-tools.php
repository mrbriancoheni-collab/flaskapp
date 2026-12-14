<?php
/**
 * Template Name: Free Tools Page
 */
get_header(); ?>

<main id="main">

    <!-- HERO -->
    <section class="tools-hero">
        <div class="container">
            <div class="page-eyebrow">Free Tools</div>
            <h1>Tools that do the work, not just the math.</h1>
            <p class="tools-hero__sub">Free, no-login calculators and generators built specifically for trade contractors running Google Ads.</p>
        </div>
    </section>

    <!-- TOOLS GRID -->
    <section class="tools-section">
        <div class="container">
            <div class="tools-grid">

                <div class="tool-card">
                    <div class="tool-card__icon">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/></svg>
                    </div>
                    <h3>Google Ads Budget Calculator</h3>
                    <p>Enter your trade, market size, and target cost-per-lead. Get a recommended daily budget with breakdown by campaign type.</p>
                    <a href="<?php echo esc_url( home_url( '/tools/google-ads-budget-calculator/' ) ); ?>" class="tool-card__cta">Open calculator &rarr;</a>
                </div>

                <div class="tool-card">
                    <div class="tool-card__icon">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 013 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
                    </div>
                    <h3>RSA Headline Generator</h3>
                    <p>Enter your trade and city. Get 15 Google-compliant RSA headlines with character counts and quality scores — in under 10 seconds.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'tools/rsa-generator' ); ?>" class="tool-card__cta">Generate headlines &rarr;</a>
                </div>

                <div class="tool-card">
                    <div class="tool-card__icon">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M22 16.92v3a2 2 0 01-2.18 2 19.79 19.79 0 01-8.63-3.07A19.5 19.5 0 013.07 9.81a19.79 19.79 0 01-3.07-8.67A2 2 0 012 .84h3a2 2 0 012 1.72c.127.96.361 1.903.7 2.81a2 2 0 01-.45 2.11L6.09 8.91a16 16 0 006 6l1.27-1.27a2 2 0 012.11-.45c.907.339 1.85.573 2.81.7A2 2 0 0122 15.92v1z"/></svg>
                    </div>
                    <h3>Cost Per Lead Calculator</h3>
                    <p>Know your true cost-per-lead and cost-per-booked-job, not just cost-per-click. See where your budget is profitable and where it's not.</p>
                    <a href="<?php echo esc_url( home_url( '/tools/cost-per-lead-calculator/' ) ); ?>" class="tool-card__cta">Calculate CPL &rarr;</a>
                </div>

                <div class="tool-card">
                    <div class="tool-card__icon">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                    </div>
                    <h3>Negative Keyword Starter List</h3>
                    <p>Pick your trade and download a CSV of 300–600 negative keywords to upload directly to Google Ads. Updated quarterly.</p>
                    <a href="<?php echo esc_url( home_url( '/tools/negative-keyword-list/' ) ); ?>" class="tool-card__cta">Download list &rarr;</a>
                </div>

                <div class="tool-card">
                    <div class="tool-card__icon">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M18 20V10"/><path d="M12 20V4"/><path d="M6 20v-6"/></svg>
                    </div>
                    <h3>Ad Spend ROI Estimator</h3>
                    <p>Enter your average ticket and close rate. See the minimum cost-per-lead that makes Google Ads profitable for your trade.</p>
                    <a href="<?php echo esc_url( home_url( '/tools/ad-spend-roi-estimator/' ) ); ?>" class="tool-card__cta">Estimate ROI &rarr;</a>
                </div>

                <div class="tool-card">
                    <div class="tool-card__icon">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
                    </div>
                    <h3>Keyword Research Tool (Trades)</h3>
                    <p>Search volume and competition data for trade-specific keywords in your market. Find the keywords worth bidding on before you spend a dime.</p>
                    <a href="<?php echo esc_url( home_url( '/tools/contractor-keyword-research/' ) ); ?>" class="tool-card__cta">Research keywords &rarr;</a>
                </div>

            </div>
        </div>
    </section>

    <!-- UPGRADE CTA -->
    <section class="tools-upgrade">
        <div class="container">
            <div class="tools-upgrade__inner">
                <h2>Want these automated for your account?</h2>
                <p>Grittie runs negative keyword management, bid optimization, and ad copy generation automatically — synced to your live Google Ads account.</p>
                <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="btn-orange">Start 14-Day Free Trial &rarr;</a>
            </div>
        </div>
    </section>

</main>

<?php get_footer();
