<?php
/**
 * Template Name: About Page
 */
get_header(); ?>

<main id="main">

    <!-- HERO -->
    <section class="inner-hero">
        <div class="container">
            <div class="inner-hero__eyebrow">About Grittie</div>
            <h1>Built for the trades. By people who've run the ads.</h1>
            <p>Grittie started because great contractors were wasting thousands on Google Ads — not because their work was bad, but because ad management is a full-time job and they already had one.</p>
        </div>
    </section>

    <!-- STORY -->
    <section class="about-section">
        <div class="container">
            <div class="about-two-col">
                <div>
                    <h2>The problem we set out to fix.</h2>
                    <p>Most Google Ads tools are built for large agencies managing Fortune 500 brands. The interface, the jargon, the pricing — none of it makes sense for a 5-truck HVAC company or a solo plumber trying to stay busy in January.</p>
                    <p>We spent two years running Google Ads for trade contractors ourselves. We learned every mistake — wrong match types, overbidding on brand terms, paying $80 a click for someone searching "HVAC school." We built Grittie to fix all of it, automatically.</p>
                    <p>Today, Grittie helps hundreds of contractors across the U.S. get more leads, spend less per click, and finally understand where their ad money goes.</p>
                </div>
                <div>
                    <h2>How it works.</h2>
                    <p>Connect your Google Ads account via secure OAuth in under 2 minutes. Grittie scans your account for waste, generates high-quality ad copy, and builds a weekly action queue of AI-vetted recommendations.</p>
                    <p>You approve with one click — or let the AI execute automatically. Either way, you spend less time in dashboards and more time running your business.</p>
                    <p>Need more than AI? Upgrade to AI + Human and get a dedicated account manager who handles everything alongside the AI, with a direct line to you on Slack or text.</p>
                    <a href="<?php echo esc_url( revforge_app_url() . 'register' ); ?>" class="btn-orange" style="margin-top:8px;display:inline-block;">Start Free &rarr;</a>
                </div>
            </div>
        </div>
    </section>

    <!-- VALUES -->
    <section class="about-values">
        <div class="container">
            <h2>What we believe.</h2>
            <div class="values-grid">
                <div class="value-card">
                    <div class="value-card__icon">⚙️</div>
                    <h3>Automation with approval</h3>
                    <p>AI should do the work. You should approve it. We'll never make changes to your campaigns without your review — unless you explicitly turn that on.</p>
                </div>
                <div class="value-card">
                    <div class="value-card__icon">📍</div>
                    <h3>Trade-specific, not generic</h3>
                    <p>HVAC, plumbing, roofing, electrical — every trade has different search behavior, seasonality, and competitive dynamics. Grittie knows the difference.</p>
                </div>
                <div class="value-card">
                    <div class="value-card__icon">💬</div>
                    <h3>Transparency over jargon</h3>
                    <p>We show you exactly what we're doing and why. No black boxes, no confusing reports, no "trust us." Your account, your money, your decisions.</p>
                </div>
            </div>
        </div>
    </section>

    <?php get_template_part( 'template-parts/cta-band' ); ?>

</main>

<?php get_footer();
