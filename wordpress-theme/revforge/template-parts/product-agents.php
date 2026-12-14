<?php
/**
 * Homepage — Agent product cards
 */
?>
<section class="agents-section" id="agents">
    <div class="container">

        <div class="section-header">
            <span class="section-eyebrow">Our agents</span>
            <h2>Three AI agents. One platform.</h2>
            <p>Each agent specializes in one channel and runs it end-to-end — no logins to manage, no agencies to brief, no guesswork.</p>
        </div>

        <div class="agents-grid">

            <!-- Google Ads Agent -->
            <div class="agent-card agent-card--google">
                <span class="agent-card__tag">Search &amp; Local</span>
                <div class="agent-card__icon" style="background:var(--orange);color:var(--charcoal)">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
                </div>
                <div class="agent-card__title">Google Ads Agent</div>
                <p class="agent-card__desc">AI that manages your Google Search campaigns 24/7. Optimizes bids, writes ad copy, blocks wasted spend, and surfaces new leads automatically.</p>
                <a href="<?php echo esc_url( home_url( '/google-ads' ) ); ?>" class="agent-card__link">
                    Explore
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                </a>
            </div>

            <!-- Facebook & Instagram Agent -->
            <div class="agent-card agent-card--facebook">
                <span class="agent-card__tag">Social &amp; Retargeting</span>
                <div class="agent-card__icon" style="background:var(--violet);color:var(--lime)">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><circle cx="12" cy="8" r="4"/><path d="M6 20v-1a6 6 0 0112 0v1"/><circle cx="19" cy="10" r="2.5"/><path d="M19 15v1a2.5 2.5 0 005 0v-1"/></svg>
                </div>
                <div class="agent-card__title">Facebook &amp; Instagram Agent</div>
                <p class="agent-card__desc">Reach homeowners in your service area on Facebook and Instagram. The agent creates ads, builds custom audiences, and retargets visitors who didn't book.</p>
                <a href="<?php echo esc_url( home_url( '/facebook-ads' ) ); ?>" class="agent-card__link">
                    Explore
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                </a>
            </div>

            <!-- Website Agent -->
            <div class="agent-card agent-card--website">
                <span class="agent-card__tag">Local SEO &amp; Conversion</span>
                <div class="agent-card__icon" style="background:var(--charcoal);color:var(--lime)">
                    <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/></svg>
                </div>
                <div class="agent-card__title">Website Agent</div>
                <p class="agent-card__desc">AI builds and maintains a conversion-optimized website for your trade business. Fast, mobile-first, loaded with local SEO from day one.</p>
                <a href="<?php echo esc_url( home_url( '/website' ) ); ?>" class="agent-card__link">
                    Explore
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                </a>
            </div>

        </div>

        <div class="agents-cta">
            <a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>" class="btn btn-outline btn-lg">View all agents &amp; pricing &rarr;</a>
        </div>

    </div>
</section>
