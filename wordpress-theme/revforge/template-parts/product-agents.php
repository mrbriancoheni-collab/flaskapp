<?php
/**
 * Homepage — All 8 agent product cards
 */
?>
<section class="agents-section" id="agents">
    <div class="container">

        <div class="section-header">
            <span class="section-eyebrow">Our agents</span>
            <h2>Eight AI agents. One&nbsp;platform.</h2>
            <p>Each agent specializes in one channel and runs it end-to-end — no logins to manage, no agencies to brief, no guesswork.</p>
        </div>

        <div class="agents-grid">

            <!-- Google Ads Agent -->
            <div class="agent-card agent-card--google">
                <span class="agent-card__tag">Search &amp; Local</span>
                <div class="agent-card__icon" style="background:var(--orange);color:var(--charcoal)">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M13 2L3 14h9l-1 8 10-12h-9l1-8z"/></svg>
                </div>
                <div class="agent-card__title">Google Ads Agent</div>
                <p class="agent-card__desc">AI manages your Google Search campaigns 24/7. Optimizes bids, writes ad copy, and blocks wasted spend automatically.</p>
                <a href="<?php echo esc_url( home_url( '/google-ads' ) ); ?>" class="agent-card__link">
                    Explore <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                </a>
            </div>

            <!-- Facebook & Instagram Agent -->
            <div class="agent-card agent-card--facebook">
                <span class="agent-card__tag">Social &amp; Retargeting</span>
                <div class="agent-card__icon" style="background:var(--violet);color:var(--lime)">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M18 2h-3a5 5 0 00-5 5v3H7v4h3v8h4v-8h3l1-4h-4V7a1 1 0 011-1h3z"/></svg>
                </div>
                <div class="agent-card__title">Facebook &amp; Instagram Agent</div>
                <p class="agent-card__desc">Reach homeowners in your service area with AI-created ads, custom audiences, and retargeting on Meta.</p>
                <a href="<?php echo esc_url( home_url( '/facebook-ads' ) ); ?>" class="agent-card__link">
                    Explore <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                </a>
            </div>

            <!-- Website Agent -->
            <div class="agent-card agent-card--website">
                <span class="agent-card__tag">SEO &amp; AEO</span>
                <div class="agent-card__icon" style="background:var(--charcoal);color:var(--lime)">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M3 9h18M9 21V9"/></svg>
                </div>
                <div class="agent-card__title">Website Agent</div>
                <p class="agent-card__desc">AI audits and edits your existing website to rank higher in search and appear in Google AI&nbsp;Overviews.</p>
                <a href="<?php echo esc_url( home_url( '/website' ) ); ?>" class="agent-card__link">
                    Explore <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                </a>
            </div>

            <!-- Local Services Ads Agent -->
            <div class="agent-card agent-card--glsa">
                <span class="agent-card__tag">Pay-Per-Lead</span>
                <div class="agent-card__icon" style="background:var(--orange);color:var(--charcoal)">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M21 10c0 7-9 13-9 13s-9-6-9-13a9 9 0 0118 0z"/><circle cx="12" cy="10" r="3"/></svg>
                </div>
                <div class="agent-card__title">Local Services Ads Agent</div>
                <p class="agent-card__desc">Manages your Google Local Services Ads — the green checkmark listings that show above everything else in local search.</p>
                <a href="<?php echo esc_url( home_url( '/local-services-ads' ) ); ?>" class="agent-card__link">
                    Explore <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                </a>
            </div>

            <!-- Google Business Profile Agent -->
            <div class="agent-card agent-card--gmb">
                <span class="agent-card__tag">Local Presence</span>
                <div class="agent-card__icon" style="background:var(--violet);color:var(--lime)">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><circle cx="12" cy="12" r="10"/><path d="M12 8v4l3 3"/></svg>
                </div>
                <div class="agent-card__title">Google Business Profile Agent</div>
                <p class="agent-card__desc">Keeps your GBP updated with fresh posts, photos, and Q&amp;A — the signals that drive map pack rankings.</p>
                <a href="<?php echo esc_url( home_url( '/google-business-profile' ) ); ?>" class="agent-card__link">
                    Explore <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                </a>
            </div>

            <!-- Reputation Agent -->
            <div class="agent-card agent-card--reputation">
                <span class="agent-card__tag">Reviews &amp; Trust</span>
                <div class="agent-card__icon" style="background:var(--orange);color:var(--charcoal)">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
                </div>
                <div class="agent-card__title">Reputation Agent</div>
                <p class="agent-card__desc">Monitors Google and Yelp reviews in real time and drafts AI responses that protect and build your brand.</p>
                <a href="<?php echo esc_url( home_url( '/reputation' ) ); ?>" class="agent-card__link">
                    Explore <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                </a>
            </div>

            <!-- LinkedIn Agent -->
            <div class="agent-card agent-card--linkedin">
                <span class="agent-card__tag">B2B &amp; Commercial</span>
                <div class="agent-card__icon" style="background:var(--violet);color:var(--lime)">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M16 8a6 6 0 016 6v7h-4v-7a2 2 0 00-2-2 2 2 0 00-2 2v7h-4v-7a6 6 0 016-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/></svg>
                </div>
                <div class="agent-card__title">LinkedIn Agent</div>
                <p class="agent-card__desc">Publishes AI-written content and runs LinkedIn campaigns to reach property managers, GCs, and commercial decision-makers.</p>
                <a href="<?php echo esc_url( home_url( '/linkedin-ads' ) ); ?>" class="agent-card__link">
                    Explore <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                </a>
            </div>

            <!-- Creative Studio -->
            <div class="agent-card agent-card--creative">
                <span class="agent-card__tag">Ad Creative</span>
                <div class="agent-card__icon" style="background:var(--charcoal);color:var(--lime)">
                    <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><circle cx="12" cy="12" r="3"/><path d="M12 1v3M12 20v3M4.22 4.22l2.12 2.12M17.66 17.66l2.12 2.12M1 12h3M20 12h3M4.22 19.78l2.12-2.12M17.66 6.34l2.12-2.12"/></svg>
                </div>
                <div class="agent-card__title">AI Creative Studio</div>
                <p class="agent-card__desc">Generates ad headlines, descriptions, and images tailored to your trade and service area — creative that converts.</p>
                <a href="<?php echo esc_url( home_url( '/creative-studio' ) ); ?>" class="agent-card__link">
                    Explore <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true" style="display:inline"><path d="M5 12h14M12 5l7 7-7 7"/></svg>
                </a>
            </div>

        </div>

        <div class="agents-cta">
            <a href="<?php echo esc_url( home_url( '/pricing' ) ); ?>" class="btn btn-outline btn-lg">View all agents &amp; pricing &rarr;</a>
        </div>

    </div>
</section>
