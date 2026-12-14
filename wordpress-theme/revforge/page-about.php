<?php
/**
 * Template Name: About Page
 */
get_header(); ?>

<main id="main">

    <!-- EDITORIAL HERO: 2-col on desktop -->
    <section class="about-hero">
        <div class="container">
            <div class="about-hero__inner">
                <div class="about-hero__headline">
                    <span class="page-eyebrow">About Grittie</span>
                    <h1>Built for the trades. By people who've run the&nbsp;ads.</h1>
                </div>
                <div class="about-hero__aside">
                    <p>Grittie started because great contractors were wasting thousands on Google Ads — not because their work was bad, but because ad management is a full-time job and they already had one.</p>
                    <p>We spent two years running Google Ads for trade contractors ourselves. We learned every mistake — wrong match types, overbidding on brand terms, paying $80 a click for someone searching "HVAC school." We built Grittie to fix all of it, automatically.</p>
                </div>
            </div>
        </div>
    </section>

    <!-- PULLQUOTE MISSION -->
    <section class="about-pullquote">
        <div class="container">
            <div class="about-pullquote__inner">
                <div class="about-pullquote__mark">&ldquo;</div>
                <blockquote class="about-pullquote__text">
                    Make world-class marketing accessible to every HVAC tech, plumber, electrician, and roofer in America — not just the ones who can afford a marketing agency.
                </blockquote>
                <cite class="about-pullquote__cite">Our mission.</cite>
            </div>
        </div>
    </section>

    <!-- STATS STRIP -->
    <section class="about-stats">
        <div class="container">
            <div class="about-stats__grid">
                <div class="about-stats__item">
                    <div class="about-stats__num">1,200+</div>
                    <div class="about-stats__label">Trade contractors<br>growing with Grittie</div>
                </div>
                <div class="about-stats__item">
                    <div class="about-stats__num">$2.1M</div>
                    <div class="about-stats__label">In ad spend saved<br>by eliminating wasted clicks</div>
                </div>
                <div class="about-stats__item">
                    <div class="about-stats__num">84</div>
                    <div class="about-stats__label">Average leads/mo<br>across all contractor types</div>
                </div>
            </div>
        </div>
    </section>

    <!-- VALUES -->
    <section class="about-values">
        <div class="container">
            <div class="about-values__header">
                <span class="page-eyebrow page-eyebrow--light">What we believe</span>
                <h2>Three things we don't compromise on.</h2>
            </div>
            <div class="about-values__grid">
                <div class="about-value-card">
                    <div class="about-value-card__num">01</div>
                    <h3>Trades first.</h3>
                    <p>Every feature is built for contractors, not agencies. If an HVAC tech can't use it on a job site in under 2 minutes, we rebuild it.</p>
                </div>
                <div class="about-value-card">
                    <div class="about-value-card__num">02</div>
                    <h3>Honest AI.</h3>
                    <p>Our AI surfaces recommendations. You approve them. We believe contractors should always be in control of their own ad spend.</p>
                </div>
                <div class="about-value-card">
                    <div class="about-value-card__num">03</div>
                    <h3>No jargon.</h3>
                    <p>We write copy like a good contractor texts: short, direct, and honest. No marketing buzzwords. No vague promises. Just what works.</p>
                </div>
            </div>
        </div>
    </section>

    <?php get_template_part( 'template-parts/cta-band' ); ?>

</main>

<?php get_footer();
