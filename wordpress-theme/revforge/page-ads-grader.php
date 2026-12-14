<?php
/**
 * Template Name: Google Ads Grader
 */
get_header();
?>

<main id="main">

    <!-- Hero -->
    <section style="background:var(--charcoal);padding:100px 0 80px;">
        <div class="container">
            <div style="max-width:720px">
                <span class="section-eyebrow" style="color:var(--lime)">Free Tool</span>
                <h1 style="color:var(--white);font-size:clamp(2rem,4vw,3rem);line-height:1.1;margin:16px 0 24px;">Find out exactly where your Google Ads budget is being&nbsp;wasted.</h1>
                <p style="color:#ccc;font-size:1.125rem;line-height:1.65;max-width:600px;margin-bottom:36px;">The Grittie Ads Grader analyzes your Google Ads account in minutes and delivers a free, detailed PDF report showing your Quality Score, wasted spend, bid inefficiencies, and the specific changes that would improve performance immediately.</p>
                <div class="hero-actions">
                    <a href="<?php echo revforge_app_url(); ?>ads-grader" class="btn btn-primary btn-lg">Grade My Ads Free</a>
                    <span style="color:#aaa;font-size:.875rem;align-self:center;">No credit card required</span>
                </div>
            </div>
        </div>
    </section>

    <!-- What you get -->
    <section style="padding:80px 0;background:var(--white);">
        <div class="container">
            <div class="section-header">
                <span class="section-eyebrow">What you get</span>
                <h2>A full Google Ads audit in your inbox in under 5&nbsp;minutes</h2>
                <p>Connect your Google Ads account, run the analysis, and receive a personalized PDF grader report — completely free.</p>
            </div>

            <div style="display:grid;grid-template-columns:repeat(2,1fr);gap:32px;margin-top:48px;">
                <?php
                $checks = [
                    ['Quality Score Analysis', 'See every keyword's Quality Score, what's dragging down your Ad Rank, and exactly what to fix to lower your cost per click.', 'var(--orange)', 'var(--charcoal)'],
                    ['Wasted Spend Report', 'The search terms you're appearing for that have never converted — and how much they've cost you over the past 90 days.', 'var(--violet)', 'var(--lime)'],
                    ['Bid Strategy Audit', 'Are you on the right bidding strategy for your budget? The report flags mismatches between your goals and your settings.', 'var(--charcoal)', 'var(--lime)'],
                    ['Ad Copy Scoring', 'Each of your ads scored on relevance, expected CTR, and landing page experience — the three factors that determine your Ad Rank.', 'var(--orange)', 'var(--charcoal)'],
                    ['Negative Keyword Gaps', 'The obvious negative keywords you're missing that are bleeding budget on irrelevant clicks right now.', 'var(--violet)', 'var(--lime)'],
                    ['Budget Pacing Check', 'Are your campaigns going dark mid-month because your budget runs out? The grader identifies spend distribution problems.', 'var(--charcoal)', 'var(--lime)'],
                ];
                foreach ( $checks as $i => $check ) : ?>
                <div style="display:flex;gap:20px;padding:28px;background:var(--concrete);border:2px solid var(--charcoal);border-radius:12px;box-shadow:4px 4px 0 <?php echo $check[1] === 'var(--lime)' ? 'var(--violet)' : 'var(--orange)'; ?>">
                    <div style="width:44px;height:44px;background:<?php echo $check[2]; ?>;border:2px solid var(--charcoal);border-radius:10px;display:flex;align-items:center;justify-content:center;flex-shrink:0;">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="<?php echo $check[3]; ?>" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
                    </div>
                    <div>
                        <strong style="font-size:1rem;display:block;margin-bottom:6px;"><?php echo esc_html( $check[0] ); ?></strong>
                        <p style="color:var(--gravel);font-size:.875rem;line-height:1.6;margin:0;"><?php echo esc_html( $check[1 === 'var(--lime)' ? 1 : 1] ); ?></p>
                    </div>
                </div>
                <?php endforeach; ?>
            </div>
        </div>
    </section>

    <!-- Sample report -->
    <section style="padding:80px 0;background:var(--concrete);">
        <div class="container">
            <div style="display:grid;grid-template-columns:1fr 1fr;gap:48px;align-items:center;">
                <div>
                    <span class="section-eyebrow">Your report</span>
                    <h2 style="margin:12px 0 20px;">A personalized PDF — not a generic&nbsp;checklist</h2>
                    <p style="color:var(--gravel);line-height:1.65;margin-bottom:24px;">The Ads Grader pulls real data from your account and builds a report specific to your campaigns, your spend level, and your industry. No generic advice — only findings based on your actual performance.</p>
                    <ul style="list-style:none;display:flex;flex-direction:column;gap:12px;">
                        <?php
                        $items = ['Account-level grade (A–F)', 'Campaign-by-campaign breakdown', 'Prioritized fix list with estimated impact', 'Shareable PDF download'];
                        foreach ( $items as $item ) : ?>
                        <li style="display:flex;gap:12px;align-items:center;">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="var(--orange)" stroke-width="2.5"><polyline points="20 6 9 17 4 12"/></svg>
                            <span style="font-size:.9375rem;"><?php echo esc_html( $item ); ?></span>
                        </li>
                        <?php endforeach; ?>
                    </ul>
                    <div style="margin-top:36px;">
                        <a href="<?php echo revforge_app_url(); ?>ads-grader" class="btn btn-primary btn-lg">Grade My Ads Free</a>
                    </div>
                </div>
                <div style="background:var(--charcoal);border:2px solid var(--charcoal);border-radius:16px;padding:40px;box-shadow:8px 8px 0 var(--orange)">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">
                        <div style="color:var(--lime);font-size:.75rem;font-weight:800;letter-spacing:.12em;text-transform:uppercase;">Grittie Ads Grade Report</div>
                        <div style="font-family:var(--font-display);font-size:2rem;color:var(--orange)">C+</div>
                    </div>
                    <div style="display:flex;flex-direction:column;gap:14px;">
                        <?php
                        $scores = [
                            ['Quality Score', '5.2 avg', 60, 'var(--orange)'],
                            ['CTR', '3.1%', 55, 'var(--lime)'],
                            ['Wasted spend', '$847/mo', 30, '#FF5A1F'],
                            ['Ad Strength', '62% Good+', 62, 'var(--lime)'],
                        ];
                        foreach ( $scores as $s ) : ?>
                        <div>
                            <div style="display:flex;justify-content:space-between;margin-bottom:6px;">
                                <span style="color:#aaa;font-size:.8125rem;"><?php echo esc_html( $s[0] ); ?></span>
                                <span style="color:#fff;font-size:.8125rem;font-weight:600;"><?php echo esc_html( $s[1] ); ?></span>
                            </div>
                            <div style="background:rgba(255,255,255,.1);border-radius:4px;height:6px;">
                                <div style="width:<?php echo $s[2]; ?>%;background:<?php echo $s[3]; ?>;height:100%;border-radius:4px;"></div>
                            </div>
                        </div>
                        <?php endforeach; ?>
                    </div>
                    <div style="margin-top:24px;padding-top:20px;border-top:1px solid rgba(255,255,255,.1);">
                        <div style="color:var(--orange);font-size:.8125rem;font-weight:700;">Top priority: Eliminate $847/mo in wasted spend on irrelevant searches</div>
                    </div>
                </div>
            </div>
        </div>
    </section>

    <!-- CTA -->
    <section class="cta-band">
        <div class="container">
            <div class="cta-band__inner">
                <h2>Free. Takes 5 minutes. See exactly where your ad budget is going.</h2>
                <div class="hero-actions">
                    <a href="<?php echo revforge_app_url(); ?>ads-grader" class="btn btn-primary btn-lg">Grade My Google Ads</a>
                    <a href="<?php echo esc_url( home_url( '/fb-ads-grader' ) ); ?>" class="btn btn-outline btn-lg">Also try: Facebook Ads Grader</a>
                </div>
            </div>
        </div>
    </section>

</main>

<?php get_footer(); ?>
