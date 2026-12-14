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
            <div class="inner-hero__eyebrow">Free Tools</div>
            <h1>Free tools for trade contractors running Google Ads.</h1>
            <p>No login required. Use them as often as you like.</p>
        </div>
    </section>

    <!-- TOOLS GRID -->
    <section class="tools-section">
        <div class="container">
            <div class="tools-grid">

                <div class="tool-card">
                    <div class="tool-card__icon">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M12 20h9"/><path d="M16.5 3.5a2.121 2.121 0 013 3L7 19l-4 1 1-4L16.5 3.5z"/></svg>
                    </div>
                    <div class="tool-card__body">
                        <h3>RSA Headline Generator <span class="tool-card__badge">Free</span></h3>
                        <p>Enter your trade and city. Get 15 Google-compliant headlines in seconds — written for homeowners, not marketing teams.</p>
                        <a href="<?php echo esc_url( revforge_app_url() . 'tools/rsa' ); ?>" class="tool-card__cta">Open tool &rarr;</a>
                    </div>
                </div>

                <div class="tool-card">
                    <div class="tool-card__icon">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
                    </div>
                    <div class="tool-card__body">
                        <h3>Negative Keyword Builder <span class="tool-card__badge">Free</span></h3>
                        <p>Select your trade. Download a ready-to-import negative keyword list that blocks DIY queries, job seekers, and irrelevant searches.</p>
                        <a href="<?php echo esc_url( revforge_app_url() . 'tools/negatives' ); ?>" class="tool-card__cta">Open tool &rarr;</a>
                    </div>
                </div>

                <div class="tool-card">
                    <div class="tool-card__icon">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><line x1="12" y1="1" x2="12" y2="23"/><path d="M17 5H9.5a3.5 3.5 0 000 7h5a3.5 3.5 0 010 7H6"/></svg>
                    </div>
                    <div class="tool-card__body">
                        <h3>Google Ads Budget Calculator <span class="tool-card__badge">Free</span></h3>
                        <p>How much should you spend? Enter your trade, city, and target leads per month. Get a recommended monthly budget with cost-per-lead estimates.</p>
                        <a href="<?php echo esc_url( revforge_app_url() . 'tools/budget' ); ?>" class="tool-card__cta">Open tool &rarr;</a>
                    </div>
                </div>

                <div class="tool-card">
                    <div class="tool-card__icon">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
                    </div>
                    <div class="tool-card__body">
                        <h3>Quality Score Checker <span class="tool-card__badge">Free</span></h3>
                        <p>Paste your keyword + headline + landing page URL. Get an estimated Quality Score and specific tips to improve it before you run the ad.</p>
                        <a href="<?php echo esc_url( revforge_app_url() . 'tools/quality-score' ); ?>" class="tool-card__cta">Open tool &rarr;</a>
                    </div>
                </div>

                <div class="tool-card">
                    <div class="tool-card__icon">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="2" ry="2"/><line x1="3" y1="9" x2="21" y2="9"/><line x1="9" y1="21" x2="9" y2="9"/></svg>
                    </div>
                    <div class="tool-card__body">
                        <h3>Campaign Structure Template <span class="tool-card__badge">Free</span></h3>
                        <p>Download a Google Sheets campaign structure template pre-built for HVAC, plumbing, roofing, or electrical contractors. Import directly into Google Ads Editor.</p>
                        <a href="<?php echo esc_url( revforge_app_url() . 'tools/template' ); ?>" class="tool-card__cta">Download template &rarr;</a>
                    </div>
                </div>

                <div class="tool-card">
                    <div class="tool-card__icon">
                        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
                    </div>
                    <div class="tool-card__body">
                        <h3>Keyword Research Tool <span class="tool-card__badge">Free</span></h3>
                        <p>Enter a trade and zip code. Get a list of high-intent local keywords with estimated search volume and competition level — no Google account needed.</p>
                        <a href="<?php echo esc_url( revforge_app_url() . 'tools/keywords' ); ?>" class="tool-card__cta">Open tool &rarr;</a>
                    </div>
                </div>

            </div>
        </div>
    </section>

    <!-- UPGRADE CTA -->
    <section style="background:var(--concrete);padding:0 0 80px;">
        <div class="container" style="text-align:center;">
            <div style="background:var(--charcoal);border-radius:var(--radius-lg);padding:52px 40px;max-width:640px;margin:0 auto;">
                <div style="font-size:.75rem;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--charcoal);background:var(--orange);border-radius:999px;padding:5px 14px;display:inline-block;margin-bottom:16px;">Want all of this automated?</div>
                <h2 style="color:var(--white);font-size:clamp(1.5rem,3vw,2rem);margin:0 0 12px;">These tools come built into Grittie.</h2>
                <p style="color:rgba(255,255,255,.65);font-size:.9375rem;line-height:1.65;margin:0 0 28px;">Start with the full AI platform for $7/mo. Connect your Google Ads account and Grittie runs these tools automatically — every week, without you lifting a finger.</p>
                <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="btn-orange">Start 14-Day Free Trial &rarr;</a>
            </div>
        </div>
    </section>

    <?php get_template_part( 'template-parts/cta-band' ); ?>

</main>

<?php get_footer();
